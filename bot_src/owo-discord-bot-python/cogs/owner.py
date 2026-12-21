"""Owner-only cog locked to OWNER_ID (1551543508991611075)."""
from __future__ import annotations

import discord
from discord.ext import commands

import config
from game_data import ITEMS
from utils import fmt_num, is_owner


def owner_only():
    async def predicate(ctx: commands.Context) -> bool:
        return is_owner(ctx.author.id)
    return commands.check(predicate)


class Owner(commands.Cog):
    def __init__(self, bot) -> None:
        self.bot = bot

    @commands.command(name="addcash", aliases=["givecash", "spawn"])
    @owner_only()
    async def addcash(self, ctx: commands.Context, member: discord.Member, amount: int) -> None:
        new_bal = await self.bot.db.add_cowoncy(member.id, int(amount), member.display_name)
        await ctx.send(
            f"👑 **| Owner Grant** — Added {self.bot.em('cowoncy')} **{fmt_num(amount)}** to **{member.display_name}**! "
            f"(New balance: **{fmt_num(new_bal)}**)"
        )

    @commands.command(name="setcash")
    @owner_only()
    async def setcash(self, ctx: commands.Context, member: discord.Member, amount: int) -> None:
        new_bal = await self.bot.db.set_cowoncy(member.id, int(amount))
        await ctx.send(f"👑 **|** Set **{member.display_name}**'s cowoncy to **{fmt_num(new_bal)}**.")

    @commands.command(name="setluck")
    @owner_only()
    async def setluck(self, ctx: commands.Context, member: discord.Member, percent: int) -> None:
        pct = max(0, min(100, int(percent)))
        await self.bot.db.update_field(member.id, "luck_override", pct)
        await ctx.send(f"🍀 **|** Set **{member.display_name}**'s luck to **{pct}%**!")

    @commands.command(name="givebox")
    @owner_only()
    async def givebox(self, ctx: commands.Context, member: discord.Member, amount: int = 10) -> None:
        total = await self.bot.db.increment_field(member.id, "lootboxes", max(1, int(amount)))
        await ctx.send(f"{self.bot.em('box')} **|** Gave **{amount}** lootbox(es) to **{member.display_name}**! (Total: **{total}**)")

    @commands.command(name="givecrate")
    @owner_only()
    async def givecrate(self, ctx: commands.Context, member: discord.Member, amount: int = 10) -> None:
        total = await self.bot.db.increment_field(member.id, "weapon_crates", max(1, int(amount)))
        await ctx.send(f"{self.bot.em('crate')} **|** Gave **{amount}** weapon crate(s) to **{member.display_name}**! (Total: **{total}**)")

    @commands.command(name="givegem")
    @owner_only()
    async def givegem(self, ctx: commands.Context, member: discord.Member, item_id: str, amount: int = 1) -> None:
        if item_id not in ITEMS:
            await ctx.send(f"**🚫 |** Unknown item ID `{item_id}`.")
            return
        await self.bot.db.add_item(member.id, item_id, max(1, int(amount)))
        it = ITEMS[item_id]
        await ctx.send(f"{self.bot.em(it['emoji'])} **|** Gave **{amount}x {it['name']}** to **{member.display_name}**!")

    @commands.command(name="syncemojis")
    @owner_only()
    async def syncemojis(self, ctx: commands.Context, mode: str = "core") -> None:
        full = mode.lower() == "all"
        msg = await ctx.send(f"⏳ **|** Syncing official OwO Bot emojis (`{'all 1,349' if full else f'first {config.SYNC_EMOJI_LIMIT}'}`)...")
        res = await self.bot.emoji_mgr.sync_emojis(full=full)
        await msg.edit(
            content=(
                f"✅ **| Emoji Sync Finished!**\n"
                f"Uploaded: **{res['uploaded']}** • Skipped: **{res['skipped']}** • Failed: **{res['failed']}** • "
                f"Total cached in SQLite: **{res['total_cached']}**"
            )
        )


async def setup(bot) -> None:
    await bot.add_cog(Owner(bot))
