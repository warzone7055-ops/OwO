"""Social, Emotes, Actions & Avatar cog — EXACT official OwO Bot embed format (Screenshot 5)."""
from __future__ import annotations

import hashlib
import json
import random
import time
from typing import Any, Dict, Optional

import aiohttp
import discord
from discord.ext import commands

import config
from game_data import RINGS
from utils import has_full_luck, is_owner, today_key


def _load_json(path) -> Dict[str, Any]:
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def _format_template(template: str, first: str, second: Optional[str] = None) -> str:
    out = template.replace("?", first, 1)
    if second is not None:
        out = out.replace("?", second, 1)
    return out


class Social(commands.Cog):
    def __init__(self, bot) -> None:
        self.bot = bot
        self.emotes_data = _load_json(config.EMOTES_DATA_PATH)
        self.s_emotes: Dict[str, Any] = self.emotes_data.get("sEmote", {})
        self.u_emotes: Dict[str, Any] = self.emotes_data.get("uEmote", {})
        self.action_media: Dict[str, Any] = _load_json(config.ACTION_MEDIA_PATH)
        self._http: Optional[aiohttp.ClientSession] = None

    async def cog_unload(self) -> None:
        if self._http and not self._http.closed:
            await self._http.close()

    async def _get_gif_url(self, key: str) -> str:
        entry = self.action_media.get(key) or self.action_media.get("hug") or {}
        reaction = entry.get("reaction", key)
        fallback_urls = entry.get("urls") or []

        # Try live SFW reaction GIF from otakugifs.xyz (fast 3s timeout), fall back to curated verified cache
        try:
            if self._http is None or self._http.closed:
                self._http = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=3))
            async with self._http.get(
                f"https://api.otakugifs.xyz/gif?reaction={reaction}",
                headers={"User-Agent": "OwO-Bot-Clone"},
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    url = data.get("url")
                    if url:
                        return url
        except Exception:
            pass

        if fallback_urls:
            return random.choice(fallback_urls)
        return "https://cdn.otakugifs.xyz/gifs/cry/50f81d885182e413.gif"

    async def _send_self_emote(self, ctx: commands.Context, key: str) -> None:
        data = self.s_emotes.get(key, {})
        if data.get("alt"):
            data = self.s_emotes.get(data["alt"], data)
        msgs = data.get("msg") or [f"? uses {key}!"]
        text = _format_template(random.choice(msgs), ctx.author.display_name)
        gif_url = await self._get_gif_url(key)

        embed = discord.Embed(color=config.DEFAULT_COLOR)
        embed.set_author(name=text, url=gif_url, icon_url=ctx.author.display_avatar.url)
        embed.set_image(url=gif_url)
        await ctx.send(embed=embed)

    async def _send_user_action(self, ctx: commands.Context, key: str, member: Optional[discord.Member]) -> None:
        # Handle 'bully' cleanly (present in Screenshot 4 help list)
        if key == "bully":
            if member is None:
                await ctx.send("**🚫 |** Wrong arguments! Please tag someone!")
                return
            if member.id == ctx.author.id:
                await ctx.send(f"D-don't bully yourself, {ctx.author.display_name}... :c")
                return
            text = random.choice([
                f"{ctx.author.display_name} bullies {member.display_name}!",
                f"{ctx.author.display_name} playfully teases {member.display_name}! >:c",
            ])
            gif_url = await self._get_gif_url("bully")
            embed = discord.Embed(color=config.DEFAULT_COLOR)
            embed.set_author(name=text, url=gif_url, icon_url=ctx.author.display_avatar.url)
            embed.set_image(url=gif_url)
            await ctx.send(embed=embed)
            return

        data = self.u_emotes.get(key, {})
        if data.get("alt"):
            data = self.u_emotes.get(data["alt"], data)

        if member is None:
            await ctx.send("**🚫 |** Wrong arguments! Please tag someone!")
            return
        if member.id == ctx.author.id:
            self_msgs = data.get("self") or [f"Aww, {ctx.author.display_name}..."]
            await ctx.send(_format_template(random.choice(self_msgs), ctx.author.display_name))
            return

        msgs = data.get("msg") or [f"? {key}s ?!"]
        text = _format_template(random.choice(msgs), ctx.author.display_name, member.display_name)
        gif_url = await self._get_gif_url(key)

        embed = discord.Embed(color=config.DEFAULT_COLOR)
        embed.set_author(name=text, url=gif_url, icon_url=ctx.author.display_avatar.url)
        embed.set_image(url=gif_url)
        await ctx.send(embed=embed)

    # ===== All 20 Official Emotes (Screenshot 3 & 4) =====
    @commands.command(name="blush")
    async def blush(self, ctx: commands.Context) -> None:
        await self._send_self_emote(ctx, "blush")

    @commands.command(name="cry")
    async def cry(self, ctx: commands.Context) -> None:
        await self._send_self_emote(ctx, "cry")

    @commands.command(name="dance")
    async def dance(self, ctx: commands.Context) -> None:
        await self._send_self_emote(ctx, "dance")

    @commands.command(name="lewd")
    async def lewd(self, ctx: commands.Context) -> None:
        await self._send_self_emote(ctx, "lewd")

    @commands.command(name="pout")
    async def pout(self, ctx: commands.Context) -> None:
        await self._send_self_emote(ctx, "pout")

    @commands.command(name="shrug")
    async def shrug(self, ctx: commands.Context) -> None:
        await self._send_self_emote(ctx, "shrug")

    @commands.command(name="sleepy")
    async def sleepy(self, ctx: commands.Context) -> None:
        await self._send_self_emote(ctx, "sleepy")

    @commands.command(name="smile", aliases=["happy", "grin"])
    async def smile(self, ctx: commands.Context) -> None:
        await self._send_self_emote(ctx, ctx.invoked_with.lower())

    @commands.command(name="smug", aliases=["scoff"])
    async def smug(self, ctx: commands.Context) -> None:
        await self._send_self_emote(ctx, ctx.invoked_with.lower())

    @commands.command(name="thumbsup", aliases=["thumbs"])
    async def thumbsup(self, ctx: commands.Context) -> None:
        await self._send_self_emote(ctx, ctx.invoked_with.lower())

    @commands.command(name="wag")
    async def wag(self, ctx: commands.Context) -> None:
        await self._send_self_emote(ctx, "wag")

    @commands.command(name="thinking", aliases=["thonking"])
    async def thinking(self, ctx: commands.Context) -> None:
        await self._send_self_emote(ctx, ctx.invoked_with.lower())

    @commands.command(name="triggered")
    async def triggered(self, ctx: commands.Context) -> None:
        await self._send_self_emote(ctx, "triggered")

    @commands.command(name="teehee")
    async def teehee(self, ctx: commands.Context) -> None:
        await self._send_self_emote(ctx, "teehee")

    @commands.command(name="deredere")
    async def deredere(self, ctx: commands.Context) -> None:
        await self._send_self_emote(ctx, "deredere")

    # ===== All 22 Official Actions (Screenshot 3 & 4) =====
    @commands.command(name="cuddle", aliases=["snuggle"])
    async def cuddle(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        await self._send_user_action(ctx, ctx.invoked_with.lower(), member)

    @commands.command(name="hug")
    async def hug(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        await self._send_user_action(ctx, "hug", member)

    @commands.command(name="kiss")
    async def kiss(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        await self._send_user_action(ctx, "kiss", member)

    @commands.command(name="lick")
    async def lick(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        await self._send_user_action(ctx, "lick", member)

    @commands.command(name="nom")
    async def nom(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        await self._send_user_action(ctx, "nom", member)

    @commands.command(name="pat", aliases=["pats"])
    async def pat(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        await self._send_user_action(ctx, ctx.invoked_with.lower(), member)

    @commands.command(name="poke", aliases=["boop"])
    async def poke(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        await self._send_user_action(ctx, ctx.invoked_with.lower(), member)

    @commands.command(name="slap")
    async def slap(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        await self._send_user_action(ctx, "slap", member)

    @commands.command(name="stare")
    async def stare(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        await self._send_user_action(ctx, "stare", member)

    @commands.command(name="highfive")
    async def highfive(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        await self._send_user_action(ctx, "highfive", member)

    @commands.command(name="bite")
    async def bite(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        await self._send_user_action(ctx, "bite", member)

    @commands.command(name="greet", aliases=["wave"])
    async def greet(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        await self._send_user_action(ctx, ctx.invoked_with.lower(), member)

    @commands.command(name="punch")
    async def punch(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        await self._send_user_action(ctx, "punch", member)

    @commands.command(name="handholding", aliases=["hold"])
    async def handholding(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        await self._send_user_action(ctx, ctx.invoked_with.lower(), member)

    @commands.command(name="tickle")
    async def tickle(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        await self._send_user_action(ctx, "tickle", member)

    @commands.command(name="kill")
    async def kill(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        await self._send_user_action(ctx, "kill", member)

    @commands.command(name="bully")
    async def bully(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        await self._send_user_action(ctx, "bully", member)

    # ===== Official Avatar command (matching src/commands/commandList/utils/avatar.js) =====
    @commands.command(name="avatar", aliases=["av", "user"])
    async def avatar(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        target = member or ctx.author
        bot_tag = f" {self.bot.em('bot', '🤖')}" if target.bot else ""
        status_txt = f"  `{target.status}`" if hasattr(target, "status") else ""
        lines = []
        if getattr(target, "nick", None):
            lines.append(f"`Nickname: {target.nick}`")
        lines.append(f"`ID: {target.id}`")
        if hasattr(target, "color") and target.color.value:
            lines.append(f"`RoleColor: #{target.color.value:06x}`")

        embed = discord.Embed(color=config.DEFAULT_COLOR)
        embed.add_field(
            name=f"{target.name}{bot_tag}{status_txt}",
            value="\n".join(lines),
            inline=False,
        )
        embed.set_image(url=target.display_avatar.with_size(1024).url)
        await ctx.send(embed=embed)

    # ===== Social economy & marriage =====
    @commands.command(name="cookie", aliases=["rep"])
    async def cookie(self, ctx: commands.Context, member: discord.Member) -> None:
        if member.id == ctx.author.id:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, share cookies with someone else!")
            return
        cd = await self.bot.db.check_cooldown(ctx.author.id, "cookie")
        if not is_owner(ctx.author.id) and cd > 0:
            m = int(cd) // 60 + 1
            await ctx.send(f"**⏱ | {ctx.author.display_name}**, wait **{m}m** before sending another cookie!")
            return
        await self.bot.db.set_cooldown(ctx.author.id, "cookie", 3600)
        total = await self.bot.db.increment_field(member.id, "cookies", 1)
        await self.bot.db.mark_checklist(ctx.author.id, today_key(), "cookie")
        await ctx.send(
            f"{self.bot.em('cookieeat')} **| {ctx.author.display_name}** gave a cookie to **{member.display_name}**! "
            f"(They now have **{total}** cookies!)"
        )

    @commands.command(name="pray", aliases=["bless"])
    async def pray(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        target = member or ctx.author
        cd = await self.bot.db.check_cooldown(ctx.author.id, "pray")
        if not is_owner(ctx.author.id) and cd > 0:
            m = int(cd) // 60 + 1
            await ctx.send(f"**⏱ | {ctx.author.display_name}**, wait **{m}m** before praying again!")
            return
        await self.bot.db.set_cooldown(ctx.author.id, "pray", 300)
        user = await self.bot.db.ensure_user(target.id, target.display_name)
        boost = 100 if has_full_luck(ctx.author.id, user) else 1
        pts = await self.bot.db.increment_field(target.id, "pray_points", boost)
        if target.id == ctx.author.id:
            await ctx.send(f"**🙏 | {ctx.author.display_name}** prays... **{'100%' if is_owner(target.id) else f'{pts}'} luck point(s)!**")
        else:
            await ctx.send(f"**🙏 | {ctx.author.display_name}** prays for **{target.display_name}**! (**{pts}** luck points!)")

    @commands.command(name="curse")
    async def curse(self, ctx: commands.Context, member: discord.Member) -> None:
        if is_owner(member.id):
            await ctx.send(f"**🛡️ | {ctx.author.display_name}**, you cannot curse the Bot Owner — they have **100% luck**!")
            return
        pts = await self.bot.db.increment_field(member.id, "pray_points", -1)
        await ctx.send(f"**👻 | {ctx.author.display_name}** cursed **{member.display_name}**! (Luck points: **{pts}**)")

    @commands.command(name="ship", aliases=["combine"])
    async def ship(self, ctx: commands.Context, first: str, second: str | None = None) -> None:
        a = first
        b = second or ctx.author.display_name
        digest = hashlib.sha256(f"{a.lower()}:{b.lower()}".encode()).hexdigest()
        pct = int(digest[:4], 16) % 101
        filled = pct // 10
        bar = "█" * filled + "░" * (10 - filled)
        await ctx.send(f"💞 **| Matchmaking** `{a}` × `{b}`\n`[{bar}]` **{pct}%**")

    @commands.command(name="level", aliases=["lvl", "xp"])
    async def level(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        target = member or ctx.author
        user = await self.bot.db.ensure_user(target.id, target.display_name)
        await ctx.send(f"⭐ **| {target.display_name}** is **Level {user['level']}** ({user['xp']:,} XP)!")

    @commands.command(name="wallpaper", aliases=["bg", "background"])
    async def wallpaper(self, ctx: commands.Context, *, name: str = "Default") -> None:
        await self.bot.db.set_user_pref(ctx.author.id, "wallpaper", name[:40])
        await ctx.send(f"🖼️ **| {ctx.author.display_name}** set profile wallpaper to **{name[:40]}**!")

    @commands.command(name="marry", aliases=["propose"])
    async def marry(self, ctx: commands.Context, member: discord.Member, ring_id: str = "1") -> None:
        if member.bot or member.id == ctx.author.id:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, pick a valid user to marry!")
            return
        if ring_id not in RINGS:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, ring ID must be `1`–`7`! Check `owo shop`.")
            return
        if not is_owner(ctx.author.id):
            ok = await self.bot.db.remove_item(ctx.author.id, ring_id, 1)
            if not ok:
                await ctx.send(f"**🚫 | {ctx.author.display_name}**, buy ring `{ring_id}` first with `owo buy {ring_id}`!")
                return
        ring = RINGS[ring_id]
        await self.bot.db.set_pending_marriage(member.id, ctx.author.id, ring_id)
        await ctx.send(
            f"{self.bot.em(ring['emoji'])} **| {ctx.author.display_name}** proposed to **{member.display_name}** with a **{ring['name']}**!\n"
            f"Reply with `owo acceptmarriage` or `owo declinemarriage` 💕"
        )

    @commands.command(name="acceptmarriage", aliases=["accept", "yes"])
    async def acceptmarriage(self, ctx: commands.Context) -> None:
        pending = await self.bot.db.pop_pending_marriage(ctx.author.id)
        if not pending:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, you don't have a pending proposal!")
            return
        ring = RINGS.get(pending["ring_id"], RINGS["1"])
        now = int(time.time())
        proposer_id = int(pending["proposer_id"])
        await self.bot.db.update_field(ctx.author.id, "partner_id", proposer_id)
        await self.bot.db.update_field(ctx.author.id, "married_ring_id", int(ring["id"]))
        await self.bot.db.update_field(ctx.author.id, "married_at", now)
        await self.bot.db.update_field(proposer_id, "partner_id", ctx.author.id)
        await self.bot.db.update_field(proposer_id, "married_ring_id", int(ring["id"]))
        await self.bot.db.update_field(proposer_id, "married_at", now)
        await ctx.send(f"{self.bot.em(ring['emoji'])} **| {ctx.author.display_name}** accepted <@{proposer_id}>'s proposal! Congratulations! 💕")

    @commands.command(name="declinemarriage", aliases=["decline", "no"])
    async def declinemarriage(self, ctx: commands.Context) -> None:
        pending = await self.bot.db.pop_pending_marriage(ctx.author.id)
        if not pending:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, you don't have a pending proposal!")
            return
        await ctx.send(f"💔 **| {ctx.author.display_name}** declined the marriage proposal.")

    @commands.command(name="divorce")
    async def divorce(self, ctx: commands.Context) -> None:
        user = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
        pid = user.get("partner_id")
        if not pid:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, you aren't married!")
            return
        await self.bot.db.update_field(ctx.author.id, "partner_id", None)
        await self.bot.db.update_field(int(pid), "partner_id", None)
        await ctx.send(f"💔 **| {ctx.author.display_name}** got divorced.")


async def setup(bot) -> None:
    await bot.add_cog(Social(bot))
