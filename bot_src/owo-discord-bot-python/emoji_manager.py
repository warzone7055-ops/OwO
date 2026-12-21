"""Auto emoji uploader & resolver for OwO Discord Bot clone.

On startup, uploads official OwO Bot emojis from emojis.json directly to:
  1. Discord Application Emojis API (up to 2,000 emojis — works on any bot without a boosted server!), OR
  2. A specific guild if EMOJI_GUILD_ID is set in .env.

Every uploaded emoji's live <:name:id> / <a:name:id> tag is saved into SQLite (owo_bot.db)
so restarts never re-upload duplicates and every bot reply automatically uses your bot's real emojis.
"""
from __future__ import annotations

import asyncio
import json
import logging
import re
from pathlib import Path
from typing import Dict, List, Optional

import aiohttp
import discord

from config import EMOJI_GUILD_ID, EMOJIS_CORE_PATH, EMOJIS_FULL_PATH, SYNC_EMOJI_LIMIT
from database import Database

log = logging.getLogger("owo.emojis")

# Clean unicode fallbacks if an emoji hasn't finished uploading yet
UNICODE_FALLBACK = {
    "cowoncy": "💵",
    "box": "📦",
    "flootbox": "🎁",
    "crate": "🧰",
    "cookieeat": "🍪",
    "essence": "✨",
    "weaponshard": "💠",
    "owo": "🐾",
    "owo_woah": "😲",
    "owo_cry": "😭",
    "check_box": "✅",
    "blank_box": "⬜",
    "cross_box": "❌",
    "common": "⚪",
    "uncommon": "🟢",
    "rare": "🔵",
    "epic": "🟣",
    "mythic": "🟠",
    "legendary": "🟡",
    "gem": "💎",
    "fabled": "🔴",
    "distorted": "🌀",
    "hidden": "🌑",
    "eggplant": "🍆",
    "heart": "❤️",
    "cherry": "🍒",
    "o_": "🅾️",
    "w_": "🇼",
    "slot_gif": "🎰",
    "coinflip": "🪙",
    "head": "🙂",
    "tail": "🔄",
    "cring": "💍",
    "uring": "💍",
    "rring": "💍",
    "ering": "💍",
    "mring": "💍",
    "lring": "💎",
    "fring": "👑",
}


def sanitize_emoji_name(name: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9_]", "_", name)
    if len(cleaned) < 2:
        cleaned = f"e_{cleaned}"
    return cleaned[:32]


def cdn_url(emoji_id: str, animated: bool) -> str:
    ext = "gif" if animated else "png"
    return f"https://cdn.discordapp.com/emojis/{emoji_id}.{ext}?size=128&quality=lossless"


class EmojiManager:
    def __init__(self, bot: discord.Client, db: Database) -> None:
        self.bot = bot
        self.db = db
        self.cache: Dict[str, str] = {}
        self.catalog_core: List[Dict] = []
        self.catalog_full: List[Dict] = []
        self._load_catalogs()

    def _load_catalogs(self) -> None:
        if EMOJIS_CORE_PATH.exists():
            self.catalog_core = json.loads(EMOJIS_CORE_PATH.read_text(encoding="utf-8"))
        if EMOJIS_FULL_PATH.exists():
            self.catalog_full = json.loads(EMOJIS_FULL_PATH.read_text(encoding="utf-8"))

    async def load_from_db(self) -> None:
        self.cache = await self.db.load_synced_emojis()
        log.info("Loaded %d synced emojis from SQLite.", len(self.cache))

    def get(self, name: str, fallback: Optional[str] = None) -> str:
        """Return live uploaded bot emoji tag, falling back gracefully to Unicode."""
        safe = sanitize_emoji_name(name)
        if name in self.cache:
            return self.cache[name]
        if safe in self.cache:
            return self.cache[safe]
        if fallback is not None:
            return fallback
        return UNICODE_FALLBACK.get(name, f":{name}:")

    async def _fetch_existing_app_emojis(self) -> Dict[str, str]:
        existing: Dict[str, str] = {}
        if hasattr(self.bot, "fetch_application_emojis"):
            try:
                app_emojis = await self.bot.fetch_application_emojis()
                for e in app_emojis:
                    tag = f"<{'a' if e.animated else ''}:{e.name}:{e.id}>"
                    existing[e.name] = tag
                    self.cache[e.name] = tag
                    await self.db.save_synced_emoji(e.name, str(e.id), bool(e.animated), tag)
            except Exception as exc:
                log.warning("Could not fetch application emojis: %s", exc)
        return existing

    async def _fetch_existing_guild_emojis(self, guild: discord.Guild) -> Dict[str, str]:
        existing: Dict[str, str] = {}
        for e in guild.emojis:
            tag = f"<{'a' if e.animated else ''}:{e.name}:{e.id}>"
            existing[e.name] = tag
            self.cache[e.name] = tag
            await self.db.save_synced_emoji(e.name, str(e.id), bool(e.animated), tag)
        return existing

    async def sync_emojis(self, limit: Optional[int] = None, full: bool = False) -> Dict[str, int]:
        """Download official OwO Bot emojis and upload any missing ones automatically."""
        source = self.catalog_full if full else self.catalog_core
        target_limit = limit if limit is not None else (len(source) if full else SYNC_EMOJI_LIMIT)
        items = source[:target_limit]

        target_guild: Optional[discord.Guild] = None
        if EMOJI_GUILD_ID:
            target_guild = self.bot.get_guild(EMOJI_GUILD_ID)

        if target_guild:
            existing = await self._fetch_existing_guild_emojis(target_guild)
            mode = f"guild:{target_guild.name}"
        else:
            existing = await self._fetch_existing_app_emojis()
            mode = "application_emojis"

        log.info("Auto-syncing emojis (%s): checking %d items (%d already present).", mode, len(items), len(existing))

        uploaded = 0
        skipped = 0
        failed = 0

        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)) as session:
            for item in items:
                raw_name = item.get("name", "")
                name = sanitize_emoji_name(raw_name)
                emoji_id = str(item.get("id", ""))
                animated = bool(item.get("a", False))

                if name in existing or name in self.cache:
                    skipped += 1
                    continue

                url = cdn_url(emoji_id, animated)
                try:
                    async with session.get(url) as resp:
                        if resp.status != 200:
                            failed += 1
                            continue
                        image_bytes = await resp.read()
                        if len(image_bytes) > 256 * 1024:
                            # Discord emoji limit is 256KB
                            failed += 1
                            continue

                    if target_guild:
                        created = await target_guild.create_custom_emoji(
                            name=name,
                            image=image_bytes,
                            reason="OwO Bot auto emoji sync",
                        )
                    else:
                        if not hasattr(self.bot, "create_application_emoji"):
                            log.error("Upgrade discord.py to >=2.5.0 for Application Emoji auto-sync!")
                            break
                        created = await self.bot.create_application_emoji(name=name, image=image_bytes)

                    tag = f"<{'a' if created.animated else ''}:{created.name}:{created.id}>"
                    self.cache[name] = tag
                    self.cache[raw_name] = tag
                    existing[name] = tag
                    await self.db.save_synced_emoji(name, str(created.id), bool(created.animated), tag, emoji_id)
                    uploaded += 1
                    # Respect Discord rate limits gently
                    await asyncio.sleep(0.6)
                except discord.HTTPException as exc:
                    failed += 1
                    log.warning("Emoji upload failed for %s: %s", name, exc)
                    if exc.status == 429:
                        await asyncio.sleep(3.0)
                    elif exc.code in (30008, 30018, 50035):
                        # Slot limit reached
                        log.warning("Emoji slot limit reached — stopping sync.")
                        break
                except Exception as exc:
                    failed += 1
                    log.warning("Unexpected error syncing %s: %s", name, exc)

        log.info("Emoji sync complete (%s): uploaded=%d skipped=%d failed=%d", mode, uploaded, skipped, failed)
        return {"uploaded": uploaded, "skipped": skipped, "failed": failed, "total_cached": len(self.cache)}
