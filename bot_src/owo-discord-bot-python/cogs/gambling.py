"""Gambling cog — slots, coinflip, dice, blackjack, lottery (owner = 100% luck!)."""
from __future__ import annotations

import asyncio
import random

import discord
from discord.ext import commands

from game_data import SLOT_SYMBOLS
from utils import OWN_MAX_BET, fmt_num, has_full_luck, is_owner, parse_amount, weighted_choice


class Gambling(commands.Cog):
    def __init__(self, bot) -> None:
        self.bot = bot

    @commands.command(name="slots", aliases=["s", "slot"])
    async def slots(self, ctx: commands.Context, bet: str = "1") -> None:
        user = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
        owner = is_owner(ctx.author.id)
        amt = parse_amount(bet, int(user["cowoncy"]), owner=owner, max_bet=OWN_MAX_BET)
        if not amt or amt <= 0:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, invalid bet amount!")
            return
        if not owner and amt > int(user["cowoncy"]):
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, you don't have enough cowoncy!")
            return
        if not owner:
            await self.bot.db.add_cowoncy(ctx.author.id, -amt, ctx.author.display_name)

        spin_e = self.bot.em("slot_gif")
        msg = await ctx.send(
            f"**`___SLOTS___`**\n"
            f"` ` {spin_e} {spin_e} {spin_e} ` ` **{ctx.author.display_name}** bet **{fmt_num(amt)}**\n"
            f"`|         |`\n`|         |`"
        )
        await asyncio.sleep(1.1)

        if has_full_luck(ctx.author.id, user):
            # Owner / 100% luck always hits o w o 10x jackpot!
            r1 = self.bot.em("o_")
            r2 = self.bot.em("w_")
            r3 = self.bot.em("o_")
            mult = 10
        else:
            s1, s2, s3 = weighted_choice(SLOT_SYMBOLS), weighted_choice(SLOT_SYMBOLS), weighted_choice(SLOT_SYMBOLS)
            r1, r2, r3 = self.bot.em(s1["emoji"]), self.bot.em(s2["emoji"]), self.bot.em(s3["emoji"])
            if s1["key"] == s2["key"] == s3["key"]:
                mult = s1["mult"]
            else:
                mult = 0

        if mult > 0:
            winnings = amt * mult
            await self.bot.db.add_cowoncy(ctx.author.id, winnings, ctx.author.display_name)
            result_line = f"`|         |`  and won **{fmt_num(winnings)}**! (x{mult})"
        else:
            result_line = "`|         |`  and won nothing... :c"

        await msg.edit(
            content=(
                f"**`___SLOTS___`**\n"
                f"` ` {r1} {r2} {r3} ` ` **{ctx.author.display_name}** bet **{fmt_num(amt)}**\n"
                f"`|         |`\n{result_line}"
            )
        )

    @commands.command(name="coinflip", aliases=["cf", "coin", "flip"])
    async def coinflip(self, ctx: commands.Context, arg1: str = "1", arg2: str = "h") -> None:
        user = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
        owner = is_owner(ctx.author.id)
        # Support both `owo cf 100 h` and `owo cf h 100`
        if arg1.lower() in ("h", "head", "heads", "t", "tail", "tails"):
            side_raw, bet_raw = arg1, arg2
        else:
            bet_raw, side_raw = arg1, arg2

        choice = "heads" if side_raw.lower().startswith("h") else "tails"
        amt = parse_amount(bet_raw, int(user["cowoncy"]), owner=owner, max_bet=OWN_MAX_BET)
        if not amt or amt <= 0:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, invalid bet amount!")
            return
        if not owner and amt > int(user["cowoncy"]):
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, you don't have enough cowoncy!")
            return
        if not owner:
            await self.bot.db.add_cowoncy(ctx.author.id, -amt, ctx.author.display_name)

        spin = self.bot.em("coinflip")
        msg = await ctx.send(f"**{ctx.author.display_name}** spent **{fmt_num(amt)}** and chose **{choice}**\nThe coin spins... {spin}")
        await asyncio.sleep(1.0)

        if has_full_luck(ctx.author.id, user):
            landed = choice
        else:
            landed = random.choice(["heads", "tails"])

        coin_e = self.bot.em("head" if landed == "heads" else "tail")
        if landed == choice:
            winnings = amt * 2
            await self.bot.db.add_cowoncy(ctx.author.id, winnings, ctx.author.display_name)
            await msg.edit(
                content=(
                    f"**{ctx.author.display_name}** spent **{fmt_num(amt)}** and chose **{choice}**\n"
                    f"The coin spins... {coin_e} and you **won {fmt_num(winnings)}**!!"
                )
            )
        else:
            await msg.edit(
                content=(
                    f"**{ctx.author.display_name}** spent **{fmt_num(amt)}** and chose **{choice}**\n"
                    f"The coin spins... {coin_e} and you lost it all... :c"
                )
            )

    @commands.command(name="dice", aliases=["rollbet"])
    async def dice(self, ctx: commands.Context, bet: str = "1") -> None:
        user = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
        owner = is_owner(ctx.author.id)
        amt = parse_amount(bet, int(user["cowoncy"]), owner=owner, max_bet=OWN_MAX_BET)
        if not amt or amt <= 0:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, invalid bet amount!")
            return
        if not owner and amt > int(user["cowoncy"]):
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, you don't have enough cowoncy!")
            return
        if not owner:
            await self.bot.db.add_cowoncy(ctx.author.id, -amt, ctx.author.display_name)

        if has_full_luck(ctx.author.id, user):
            you, bot_roll = 6, 1
        else:
            you, bot_roll = random.randint(1, 6), random.randint(1, 6)

        if you > bot_roll:
            await self.bot.db.add_cowoncy(ctx.author.id, amt * 2, ctx.author.display_name)
            res = f"You **won {fmt_num(amt * 2)}**!"
        elif you == bot_roll:
            await self.bot.db.add_cowoncy(ctx.author.id, amt, ctx.author.display_name)
            res = "It's a **tie**! Bet refunded."
        else:
            res = "You lost!"
        await ctx.send(f"🎲 **| {ctx.author.display_name}** rolled **{you}** vs OwO's **{bot_roll}** — {res}")

    @commands.command(name="blackjack", aliases=["bj"])
    async def blackjack(self, ctx: commands.Context, bet: str = "10") -> None:
        user = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
        owner = is_owner(ctx.author.id)
        amt = parse_amount(bet, int(user["cowoncy"]), owner=owner, max_bet=OWN_MAX_BET)
        if not amt or amt <= 0:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, invalid bet!")
            return
        if not owner and amt > int(user["cowoncy"]):
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, not enough cowoncy!")
            return
        if not owner:
            await self.bot.db.add_cowoncy(ctx.author.id, -amt, ctx.author.display_name)

        if has_full_luck(ctx.author.id, user):
            p_score, d_score = 21, 18
        else:
            p_score = random.randint(13, 21)
            d_score = random.randint(15, 22)

        if d_score > 21 or p_score > d_score:
            win_amt = int(amt * (2.5 if p_score == 21 else 2))
            await self.bot.db.add_cowoncy(ctx.author.id, win_amt, ctx.author.display_name)
            outcome = f"**Won {fmt_num(win_amt)}** cowoncy!"
        elif p_score == d_score:
            await self.bot.db.add_cowoncy(ctx.author.id, amt, ctx.author.display_name)
            outcome = "**Push!** Bet returned."
        else:
            outcome = "You lost!"

        await ctx.send(f"🃏 **| Blackjack** — **{ctx.author.display_name}:** `{p_score}` vs **Dealer:** `{d_score}` → {outcome}")

    @commands.command(name="lottery", aliases=["lotto"])
    async def lottery(self, ctx: commands.Context, bet: str | None = None) -> None:
        if not bet:
            mine, total, cnt = await self.bot.db.get_lottery_summary(ctx.author.id)
            await ctx.send(f"🎟️ **| Lottery Jackpot:** **{fmt_num(total)}** cowoncy ({cnt} players) • Your tickets: **{fmt_num(mine)}**")
            return
        user = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
        owner = is_owner(ctx.author.id)
        amt = parse_amount(bet, int(user["cowoncy"]), owner=owner)
        if not amt or amt <= 0:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, invalid amount!")
            return
        if not owner and amt > int(user["cowoncy"]):
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, not enough cowoncy!")
            return
        if not owner:
            await self.bot.db.add_cowoncy(ctx.author.id, -amt, ctx.author.display_name)
        mine, total = await self.bot.db.add_lottery(ctx.author.id, amt)
        await ctx.send(f"🎟️ **| {ctx.author.display_name}** entered **{fmt_num(amt)}** cowoncy! (Total bet: **{fmt_num(mine)}** • Pot: **{fmt_num(total)}**)")

    @commands.command(name="highlow", aliases=["hl"])
    async def highlow(self, ctx: commands.Context, bet: str = "10", guess: str = "high") -> None:
        user = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
        owner = is_owner(ctx.author.id)
        amt = parse_amount(bet, int(user["cowoncy"]), owner=owner, max_bet=OWN_MAX_BET)
        if not amt or amt <= 0:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, invalid bet amount!")
            return
        if not owner and amt > int(user["cowoncy"]):
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, you don't have enough cowoncy!")
            return
        if not owner:
            await self.bot.db.add_cowoncy(ctx.author.id, -amt, ctx.author.display_name)

        g = "high" if guess.lower().startswith("h") else "low"
        hint = random.randint(25, 75)
        if has_full_luck(ctx.author.id, user):
            rolled = min(100, hint + 15) if g == "high" else max(1, hint - 15)
        else:
            rolled = random.randint(1, 100)
        win = (g == "high" and rolled >= hint) or (g == "low" and rolled <= hint)
        if win:
            winnings = amt * 2
            await self.bot.db.add_cowoncy(ctx.author.id, winnings, ctx.author.display_name)
            await ctx.send(f"📈 **| High-Low** — Hint `{hint}` → Rolled **`{rolled}`** ({g}) — You **won {fmt_num(winnings)}**!")
        else:
            await ctx.send(f"📉 **| High-Low** — Hint `{hint}` → Rolled **`{rolled}`** ({g}) — You lost!")

    @commands.command(name="mines", aliases=["mine"])
    async def mines(self, ctx: commands.Context, bet: str = "10", picks: int = 3) -> None:
        user = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
        owner = is_owner(ctx.author.id)
        amt = parse_amount(bet, int(user["cowoncy"]), owner=owner, max_bet=OWN_MAX_BET)
        if not amt or amt <= 0:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, invalid bet amount!")
            return
        if not owner and amt > int(user["cowoncy"]):
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, you don't have enough cowoncy!")
            return
        if not owner:
            await self.bot.db.add_cowoncy(ctx.author.id, -amt, ctx.author.display_name)

        p = max(1, min(6, int(picks)))
        safe = True if has_full_luck(ctx.author.id, user) else random.random() < (0.72 ** p)
        if safe:
            mult = round(1.0 + p * 0.45, 2)
            winnings = int(amt * mult)
            await self.bot.db.add_cowoncy(ctx.author.id, winnings, ctx.author.display_name)
            await ctx.send(f"💎 **| Mines** — Cleared **{p}** safe tiles! Won **{fmt_num(winnings)}** cowoncy (**x{mult}**)!")
        else:
            await ctx.send(f"💣 **| Mines** — BOOM! You hit a mine after trying **{p}** tiles!")

    @commands.command(name="snailgarden", aliases=["sg", "snail"])
    async def snailgarden(self, ctx: commands.Context, bet: str = "10", snail: int = 1) -> None:
        user = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
        owner = is_owner(ctx.author.id)
        amt = parse_amount(bet, int(user["cowoncy"]), owner=owner, max_bet=OWN_MAX_BET)
        if not amt or amt <= 0:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, invalid bet amount!")
            return
        if not owner and amt > int(user["cowoncy"]):
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, you don't have enough cowoncy!")
            return
        if not owner:
            await self.bot.db.add_cowoncy(ctx.author.id, -amt, ctx.author.display_name)

        pick = max(1, min(4, int(snail)))
        winner = pick if has_full_luck(ctx.author.id, user) else random.randint(1, 4)
        track = "\n".join(f"Snail #{i}: {'🏁 🐌' if i == winner else '· · 🐌'}" for i in range(1, 5))
        if winner == pick:
            winnings = amt * 4
            await self.bot.db.add_cowoncy(ctx.author.id, winnings, ctx.author.display_name)
            await ctx.send(f"🐌 **| Snail Race!**\n{track}\n🏆 **Snail #{winner}** won! You picked #{pick} and won **{fmt_num(winnings)}**!")
        else:
            await ctx.send(f"🐌 **| Snail Race!**\n{track}\nSnail #{winner} won... better luck next time!")


async def setup(bot) -> None:
    await bot.add_cog(Gambling(bot))
