"""Main entrypoint for the Python OwO Discord Bot clone."""
from __future__ import annotations

import asyncio
import logging
import sys

import discord
from discord.ext import commands, tasks

import config
from database import Database
from emoji_manager import EmojiManager

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
)
log = logging.getLogger("owo.bot")


def build_prefixes():
    """Accept case-insensitive 'owo ', 'owo', 'o ', etc. just like real OwO Bot."""
    prefixes = []
    for p in config.PREFIXES:
        prefixes.extend([f"{p} ", f"{p.upper()} ", f"{p.capitalize()} ", p, p.upper(), p.capitalize()])
    return prefixes


class OwOBot(commands.Bot):
    def __init__(self) -> None:
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        super().__init__(
            command_prefix=commands.when_mentioned_or(*build_prefixes()),
            intents=intents,
            case_insensitive=True,
            help_command=None,
        )
        self.db = Database(config.DB_PATH)
        self.emoji_mgr = EmojiManager(self, self.db)
        self._did_auto_sync = False

    def em(self, name: str, fallback: str | None = None) -> str:
        return self.emoji_mgr.get(name, fallback)

    async def update_official_presence(self) -> None:
        """Exact official Discord-OwO-Bot status from src/utils/InfoUpdater.js."""
        guild_str = f"{len(self.guilds):,}"
        status_name = config.BOT_STATUS_TEXT.format(guilds=guild_str)
        try:
            await self.change_presence(
                status=discord.Status.online,
                activity=discord.Streaming(name=status_name, url=config.BOT_STATUS_URL),
            )
        except Exception as exc:
            log.warning("Could not update presence: %s", exc)

    @tasks.loop(minutes=5)
    async def presence_loop(self) -> None:
        await self.update_official_presence()

    @presence_loop.before_loop
    async def before_presence_loop(self) -> None:
        await self.wait_until_ready()

    async def setup_hook(self) -> None:
        await self.db.connect()
        await self.emoji_mgr.load_from_db()

        extensions = [
            "cogs.rankings",
            "cogs.economy",
            "cogs.animals",
            "cogs.gambling",
            "cogs.social",
            "cogs.fun_memes",
            "cogs.utility",
            "cogs.owner",
        ]
        for ext in extensions:
            await self.load_extension(ext)
            log.info("Loaded cog: %s", ext)

    async def on_message(self, message: discord.Message) -> None:
        if message.author.bot:
            return

        # Support per-server custom prefix saved in SQLite guild_settings
        prefixes = list(config.PREFIXES)
        if message.guild:
            custom_prefix = await self.db.get_guild_prefix(message.guild.id)
            if custom_prefix:
                prefixes.insert(0, custom_prefix.lower())

        lowered = message.content.lower()
        for p in prefixes:
            if lowered == p:
                message.content = f"owo help"
                break
            if lowered.startswith(f"{p} "):
                message.content = "owo " + message.content[len(p) + 1 :]
                break
            if p == "owo" and lowered.startswith("owo") and len(lowered) > 3 and lowered[3].isalpha():
                message.content = "owo " + message.content[3:]
                break
        await self.process_commands(message)

    async def on_ready(self) -> None:
        log.info(
            "Logged in as %s (ID: %s) | Owner ID: %s | Bio: %s",
            self.user,
            self.user.id if self.user else "?",
            config.OWNER_ID,
            config.BOT_BIO,
        )
        await self.update_official_presence()
        if not self.presence_loop.is_running():
            self.presence_loop.start()

        if config.AUTO_SYNC_EMOJIS and not self._did_auto_sync:
            self._did_auto_sync = True
            asyncio.create_task(self.emoji_mgr.sync_emojis(limit=config.SYNC_EMOJI_LIMIT, full=False))

    async def on_command_error(self, ctx: commands.Context, error: commands.CommandError) -> None:
        if isinstance(error, commands.CommandNotFound):
            return
        if isinstance(error, commands.MissingRequiredArgument):
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, missing argument: `{error.param.name}`! Check `owo help`.")
            return
        if isinstance(error, commands.BadArgument):
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, invalid argument! Please check your command syntax.")
            return
        if isinstance(error, commands.CheckFailure):
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, only the bot owner or authorized admin can run this command!")
            return
        log.exception("Command error in %s: %s", ctx.command, error)
        await ctx.send(f"**⚠️ | {ctx.author.display_name}**, something went wrong running `{ctx.command}`.")

    async def close(self) -> None:
        if self.presence_loop.is_running():
            self.presence_loop.cancel()
        await self.db.close()
        await super().close()


async def main() -> None:
    if not config.DISCORD_TOKEN:
        print("ERROR: DISCORD_TOKEN is missing! Copy .env.example to .env and paste your bot token.")
        sys.exit(1)
    bot = OwOBot()
    async with bot:
        await bot.start(config.DISCORD_TOKEN)


if __name__ == "__main__":
    asyncio.run(main())
