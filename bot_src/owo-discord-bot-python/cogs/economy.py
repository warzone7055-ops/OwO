"""Economy cog — exact OwO Bot replies for cowoncy, daily, give, checklist, quest, shop, buy, inv, sell, sacrifice, top, profile."""
from __future__ import annotations

import random
import time

import discord
from discord.ext import commands

import config
from game_data import ANIMAL_META, ITEMS, QUEST_TEMPLATES, RANK_MAP, RINGS
from utils import effective_luck_pct, fmt_num, has_full_luck, is_owner, parse_amount, today_key


class Economy(commands.Cog):
    def __init__(self, bot) -> None:
        self.bot = bot

    @commands.command(name="cash", aliases=["cowoncy", "money", "bal", "balance"])
    async def cash(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        target = member or ctx.author
        user = await self.bot.db.ensure_user(target.id, target.display_name)
        e_cash = self.bot.em("cowoncy")
        if is_owner(target.id):
            await ctx.send(f"{e_cash} **| {target.display_name}**, you currently have **__∞ (Owner)__** cowoncy! *(Stored: {fmt_num(user['cowoncy'])})*")
            return
        await ctx.send(f"{e_cash} **| {target.display_name}**, you currently have **__{fmt_num(user['cowoncy'])}__** cowoncy!")

    @commands.command(name="daily")
    async def daily(self, ctx: commands.Context) -> None:
        user = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
        now = int(time.time())
        last = int(user["last_daily"])
        if not is_owner(ctx.author.id) and now - last < 86400:
            rem = 86400 - (now - last)
            h, m = divmod(rem // 60, 60)
            await ctx.send(f"**⏱ | {ctx.author.display_name}**, you need to wait **{h}h {m}m** to claim your next daily!")
            return

        streak = int(user["daily_streak"]) + 1 if (now - last) < 172800 else 1
        reward = min(5000, 100 + streak * 50) + (500 if has_full_luck(ctx.author.id, user) else random.randint(0, 250))
        await self.bot.db.add_cowoncy(ctx.author.id, reward, ctx.author.display_name)
        await self.bot.db.update_field(ctx.author.id, "daily_streak", streak)
        await self.bot.db.update_field(ctx.author.id, "last_daily", now)
        await self.bot.db.mark_checklist(ctx.author.id, today_key(), "daily")
        e_cash = self.bot.em("cowoncy")
        e_box = self.bot.em("box")
        bonus_box = ""
        if has_full_luck(ctx.author.id, user) or random.random() < 0.25:
            await self.bot.db.increment_field(ctx.author.id, "lootboxes", 1)
            bonus_box = f"\n{e_box} **|** You also received **1 lootbox**!"
        await ctx.send(
            f"{e_cash} **| {ctx.author.display_name}**, Here is your daily **__{fmt_num(reward)}__** cowoncy!\n"
            f"**🔥 |** Your current streak is **{streak}** day(s)!{bonus_box}"
        )

    @commands.command(name="give", aliases=["send", "pay"])
    async def give(self, ctx: commands.Context, member: discord.Member, amount: str) -> None:
        if member.bot:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, you can't send cowoncy to a bot!")
            return
        if member.id == ctx.author.id:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, you can't send cowoncy to yourself!")
            return

        sender = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
        owner = is_owner(ctx.author.id)
        parsed = parse_amount(amount, int(sender["cowoncy"]), owner=owner)
        if not parsed or parsed <= 0:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, please enter a valid amount! Example: `owo give @user 500`")
            return

        if not owner:
            if parsed > int(sender["cowoncy"]):
                await ctx.send(f"**🚫 | {ctx.author.display_name}**, you don't have enough cowoncy!")
                return
            await self.bot.db.add_cowoncy(ctx.author.id, -parsed, ctx.author.display_name)

        # Owner (1551543508991611075) can send ANY amount to anyone without deduction!
        await self.bot.db.add_cowoncy(member.id, parsed, member.display_name)
        e_cash = self.bot.em("cowoncy")
        await ctx.send(
            f"{e_cash} **| {ctx.author.display_name}** sent **{fmt_num(parsed)} cowoncy** to **{member.display_name}**!"
        )

    @commands.command(name="checklist", aliases=["cl"])
    async def checklist(self, ctx: commands.Context) -> None:
        tasks = await self.bot.db.get_checklist(ctx.author.id, today_key())
        ok = self.bot.em("check_box")
        no = self.bot.em("blank_box")
        e_box = self.bot.em("box")
        e_crate = self.bot.em("crate")
        lines = [
            f"{ok if tasks.get('daily') else no} Claim your `owo daily`",
            f"{ok if tasks.get('cookie') else no} Send a `owo cookie`",
            f"{ok if tasks.get('hunt') else no} Go on a `owo hunt`",
            f"{ok if tasks.get('battle') else no} Win or play `owo battle`",
            f"{ok if tasks.get('vote') else no} Claim bonus reward with `owo claim`",
        ]
        embed = discord.Embed(
            title=f"{ctx.author.display_name}'s Daily Checklist",
            description="\n".join(lines),
            color=config.DEFAULT_COLOR,
        )
        embed.set_footer(text=f"Daily resets at 00:00 UTC • {e_box} Box / {e_crate} Crate rewards")
        await ctx.send(embed=embed)

    @commands.command(name="claim", aliases=["vote"])
    async def claim(self, ctx: commands.Context) -> None:
        cd = await self.bot.db.check_cooldown(ctx.author.id, "claim")
        if not is_owner(ctx.author.id) and cd > 0:
            h, m = divmod(int(cd) // 60, 60)
            await ctx.send(f"**⏱ | {ctx.author.display_name}**, come back in **{h}h {m}m** to claim again!")
            return
        await self.bot.db.set_cooldown(ctx.author.id, "claim", 43200)
        await self.bot.db.increment_field(ctx.author.id, "lootboxes", 1)
        await self.bot.db.increment_field(ctx.author.id, "weapon_crates", 1)
        await self.bot.db.add_cowoncy(ctx.author.id, 1000, ctx.author.display_name)
        await self.bot.db.mark_checklist(ctx.author.id, today_key(), "vote")
        await ctx.send(
            f"{self.bot.em('box')} **| {ctx.author.display_name}**, you claimed **1 Lootbox**, "
            f"{self.bot.em('crate')} **1 Weapon Crate**, and {self.bot.em('cowoncy')} **1,000 cowoncy**!"
        )

    @commands.command(name="quest")
    async def quest(self, ctx: commands.Context) -> None:
        picks = random.sample(QUEST_TEMPLATES, 3)
        embed = discord.Embed(
            title=f"📜 {ctx.author.display_name}'s Quest Log",
            description="\n\n".join(f"**{i+1}.** {q}" for i, q in enumerate(picks)),
            color=config.ACCENT_CYAN,
        )
        await ctx.send(embed=embed)

    @commands.command(name="shop", aliases=["store"])
    async def shop(self, ctx: commands.Context) -> None:
        e_cash = self.bot.em("cowoncy")
        lines = []
        for rid, r in RINGS.items():
            lines.append(f"`{rid}` {self.bot.em(r['emoji'])} **{r['name']}** — {e_cash} **{fmt_num(r['price'])}**")
        embed = discord.Embed(
            title="🛍️ OwO Shop — Official Rings",
            description="\n".join(lines) + "\n\nUse `owo buy <id>` to purchase!",
            color=config.DEFAULT_COLOR,
        )
        await ctx.send(embed=embed)

    @commands.command(name="buy")
    async def buy(self, ctx: commands.Context, item_id: str, amount: int = 1) -> None:
        item_id = item_id.strip()
        if item_id not in RINGS:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, item `{item_id}` not found! Check `owo shop`.")
            return
        qty = max(1, min(100, int(amount)))
        ring = RINGS[item_id]
        cost = ring["price"] * qty
        user = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
        if not is_owner(ctx.author.id):
            if int(user["cowoncy"]) < cost:
                await ctx.send(f"**🚫 | {ctx.author.display_name}**, you need **{fmt_num(cost)}** cowoncy to buy {qty}x {ring['name']}!")
                return
            await self.bot.db.add_cowoncy(ctx.author.id, -cost, ctx.author.display_name)
        await self.bot.db.add_item(ctx.author.id, item_id, qty)
        await ctx.send(
            f"{self.bot.em(ring['emoji'])} **| {ctx.author.display_name}**, you bought **{qty}x {ring['name']}** "
            f"for {self.bot.em('cowoncy')} **{fmt_num(cost)}** cowoncy!"
        )

    @commands.command(name="inventory", aliases=["inv", "items"])
    async def inventory(self, ctx: commands.Context) -> None:
        user = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
        inv = await self.bot.db.get_inventory(ctx.author.id)
        active = await self.bot.db.get_active_gems(ctx.author.id)

        lines = [
            f"`050` {self.bot.em('box')} **Lootbox** ×{user['lootboxes']}",
            f"`100` {self.bot.em('crate')} **Weapon Crate** ×{user['weapon_crates']}",
            f"{self.bot.em('essence')} **Essence** ×{fmt_num(user['essence'])}  •  {self.bot.em('weaponshard')} **Shards** ×{fmt_num(user['weapon_shards'])}",
        ]
        for item_id, cnt in sorted(inv.items()):
            if item_id in RINGS:
                r = RINGS[item_id]
                lines.append(f"`{item_id}` {self.bot.em(r['emoji'])} **{r['name']}** ×{cnt}")
            elif item_id in ITEMS:
                it = ITEMS[item_id]
                lines.append(f"`{item_id}` {self.bot.em(it['emoji'])} **{it['name']}** ×{cnt}")
            else:
                lines.append(f"`{item_id}` Item ×{cnt}")

        if active:
            lines.append("\n**Active Gems:**")
            for slot, info in active.items():
                meta = ITEMS.get(info["item_id"], {"name": info["item_id"], "emoji": "gem"})
                lines.append(f"{self.bot.em(meta['emoji'])} **{meta['name']}** ({info['uses_left']} hunts left)")

        embed = discord.Embed(
            title=f"====== {ctx.author.display_name}'s Inventory ======",
            description="\n".join(lines),
            color=config.DEFAULT_COLOR,
        )
        await ctx.send(embed=embed)

    @commands.command(name="sell")
    async def sell(self, ctx: commands.Context, target: str = "all") -> None:
        zoo = await self.bot.db.get_zoo(ctx.author.id)
        if not zoo:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, you don't have any animals to sell!")
            return
        t = target.lower()
        total_cash = 0
        sold_count = 0
        for row in zoo:
            akey = row["animal_key"]
            rkey = row["rank_key"]
            if t != "all" and t not in (akey, rkey):
                continue
            removed = await self.bot.db.remove_animal(ctx.author.id, akey, int(row["count"]))
            sold_count += removed
            total_cash += removed * RANK_MAP[rkey]["price"]
        if sold_count == 0:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, no matching animals found for `{target}`.")
            return
        await self.bot.db.add_cowoncy(ctx.author.id, total_cash, ctx.author.display_name)
        await ctx.send(
            f"{self.bot.em('cowoncy')} **| {ctx.author.display_name}**, sold **{fmt_num(sold_count)}** animal(s) "
            f"for **__{fmt_num(total_cash)}__ cowoncy**!"
        )

    @commands.command(name="sacrifice", aliases=["sac"])
    async def sacrifice(self, ctx: commands.Context, target: str = "all") -> None:
        zoo = await self.bot.db.get_zoo(ctx.author.id)
        if not zoo:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, you don't have any animals to sacrifice!")
            return
        t = target.lower()
        total_ess = 0
        sac_count = 0
        for row in zoo:
            akey = row["animal_key"]
            rkey = row["rank_key"]
            if t != "all" and t not in (akey, rkey):
                continue
            removed = await self.bot.db.remove_animal(ctx.author.id, akey, int(row["count"]))
            sac_count += removed
            total_ess += removed * RANK_MAP[rkey]["essence"]
        if sac_count == 0:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, no matching animals found for `{target}`.")
            return
        await self.bot.db.increment_field(ctx.author.id, "essence", total_ess)
        await ctx.send(
            f"{self.bot.em('essence')} **| {ctx.author.display_name}**, sacrificed **{fmt_num(sac_count)}** animal(s) "
            f"for **__{fmt_num(total_ess)}__ essence**!"
        )

    @commands.command(name="profile", aliases=["p"])
    async def profile(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        target = member or ctx.author
        user = await self.bot.db.ensure_user(target.id, target.display_name)
        luck = effective_luck_pct(target.id, user)
        badge = " 👑 Owner" if is_owner(target.id) else ""
        embed = discord.Embed(
            title=f"{target.display_name}{badge}",
            description=user["bio"],
            color=config.DEFAULT_COLOR,
        )
        embed.set_thumbnail(url=target.display_avatar.url)
        embed.add_field(name="Cowoncy", value=f"{self.bot.em('cowoncy')} {'∞ (Owner)' if is_owner(target.id) else fmt_num(user['cowoncy'])}", inline=True)
        embed.add_field(name="Level / XP", value=f"Lv **{user['level']}** ({fmt_num(user['xp'])} XP)", inline=True)
        embed.add_field(name="Luck", value=f"**{luck}%**", inline=True)
        embed.add_field(name="Hunts", value=fmt_num(user["total_hunts"]), inline=True)
        embed.add_field(name="Battles / Wins", value=f"{user['total_battles']} / {user['total_wins']}", inline=True)
        embed.add_field(name="Cookies", value=f"{self.bot.em('cookieeat')} {user['cookies']}", inline=True)
        await ctx.send(embed=embed)


async def setup(bot) -> None:
    await bot.add_cog(Economy(bot))
