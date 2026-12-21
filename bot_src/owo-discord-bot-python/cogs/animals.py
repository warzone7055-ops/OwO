"""Animals & Battle cog — hunt, zoo, owodex, lootbox, crate, use, autohunt, battle, team."""
from __future__ import annotations

import random

import discord
from discord.ext import commands

import config
from game_data import ANIMAL_META, ANIMALS, ITEMS, RANK_MAP, RANKS, WEAPONS
from utils import fmt_num, has_full_luck, is_owner, today_key, weighted_choice


class Animals(commands.Cog):
    def __init__(self, bot) -> None:
        self.bot = bot

    def _pick_rank(self, full_luck: bool, luck_boost: int) -> dict:
        if full_luck:
            # Owner / 100% luck ALWAYS pulls Legendary / Gem / Fabled / Distorted / Hidden!
            elite = [r for r in RANKS if r["tier"] >= 6]
            return random.choice(elite)
        if luck_boost > 0:
            shifted = []
            for r in RANKS:
                w = r["weight"] * (1.0 + (luck_boost / 40.0) * r["tier"])
                shifted.append({**r, "weight": w})
            return weighted_choice(shifted)
        return weighted_choice(RANKS)

    @commands.command(name="hunt", aliases=["h"])
    async def hunt(self, ctx: commands.Context) -> None:
        cd = await self.bot.db.check_cooldown(ctx.author.id, "hunt")
        if not is_owner(ctx.author.id) and cd > 0:
            await ctx.send(f"**⏱ | {ctx.author.display_name}**, please wait **{cd:.1f}s** before hunting again!")
            return

        user = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
        cost = 5
        if not is_owner(ctx.author.id):
            if int(user["cowoncy"]) < cost:
                await ctx.send(f"**🚫 | {ctx.author.display_name}**, you need **5 cowoncy** to hunt!")
                return
            await self.bot.db.add_cowoncy(ctx.author.id, -cost, ctx.author.display_name)
            await self.bot.db.set_cooldown(ctx.author.id, "hunt", 15)

        full_luck = has_full_luck(ctx.author.id, user)
        active = await self.bot.db.get_active_gems(ctx.author.id)

        extra_animals = 0
        mult = 1
        gem_luck = int(user.get("pray_points", 0))
        if "hunt" in active:
            extra_animals += ITEMS.get(active["hunt"]["item_id"], {}).get("bonus", 1)
        if "lucky" in active:
            extra_animals += ITEMS.get(active["lucky"]["item_id"], {}).get("bonus", 1)
            gem_luck += 25
        if "emp" in active:
            mult *= ITEMS.get(active["emp"]["item_id"], {}).get("mult", 2)

        count = (1 + extra_animals) * mult
        found = []
        total_xp = 0
        for _ in range(min(count, 16)):
            rank = self._pick_rank(full_luck, gem_luck)
            akey, aicon = random.choice(ANIMALS[rank["key"]])
            await self.bot.db.add_animal(ctx.author.id, akey, rank["key"], 1)
            total_xp += rank["xp"]
            found.append(f"{self.bot.em(rank['emoji'])} **{aicon} {akey}**")

        await self.bot.db.increment_field(ctx.author.id, "total_hunts", 1)
        await self.bot.db.add_xp(ctx.author.id, total_xp)
        await self.bot.db.mark_checklist(ctx.author.id, today_key(), "hunt")
        broken = await self.bot.db.consume_active_gems(ctx.author.id)

        extra_note = ""
        if full_luck or random.random() < 0.08:
            await self.bot.db.increment_field(ctx.author.id, "lootboxes", 1)
            extra_note += f"\n{self.bot.em('box')} **|** You also found a **Lootbox**!"
        if broken:
            names = ", ".join(ITEMS.get(b, {"name": b})["name"] for b in broken)
            extra_note += f"\n💔 **|** Your gem broke: **{names}**"

        await ctx.send(
            f"**🌱 | {ctx.author.display_name}** spent **5** cowoncy and caught:\n"
            f"{', '.join(found)}\n"
            f"*Gained +{fmt_num(total_xp)} XP*{extra_note}"
        )

    @commands.command(name="autohunt", aliases=["ah", "huntbot", "hb"])
    async def autohunt(self, ctx: commands.Context, amount: int = 5) -> None:
        user = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
        n = max(1, min(20, int(amount)))
        full_luck = has_full_luck(ctx.author.id, user)
        caught_counts: dict[str, int] = {}
        xp_gain = 0
        for _ in range(n):
            rank = self._pick_rank(full_luck, int(user.get("pray_points", 0)))
            akey, aicon = random.choice(ANIMALS[rank["key"]])
            await self.bot.db.add_animal(ctx.author.id, akey, rank["key"], 1)
            label = f"{aicon} {akey}"
            caught_counts[label] = caught_counts.get(label, 0) + 1
            xp_gain += rank["xp"]
        await self.bot.db.increment_field(ctx.author.id, "total_hunts", n)
        ess_gain = sum(RANK_MAP[r]["essence"] for r in RANKS if r["tier"] == (6 if full_luck else 2)) * n
        ess_gain = max(n * 10, ess_gain)
        await self.bot.db.increment_field(ctx.author.id, "huntbot_essence", ess_gain)
        await self.bot.db.increment_field(ctx.author.id, "essence", ess_gain)
        await self.bot.db.add_xp(ctx.author.id, xp_gain)
        summary = ", ".join(f"{k}×{v}" for k, v in caught_counts.items())
        await ctx.send(
            f"**🤖 | {ctx.author.display_name}**, HuntBot returned with **{n}** animals!\n"
            f"{summary}\n"
            f"*{self.bot.em('essence')} +{fmt_num(ess_gain)} essence • +{fmt_num(xp_gain)} XP*"
        )

    @commands.command(name="zoo", aliases=["z"])
    async def zoo(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        target = member or ctx.author
        rows = await self.bot.db.get_zoo(target.id)
        if not rows:
            await ctx.send(f"**🌿 | {target.display_name}**, your zoo is empty! Use `owo hunt` to catch animals.")
            return
        grouped: dict[str, list[str]] = {}
        total_pts = 0
        for r in rows:
            rkey = r["rank_key"]
            meta = ANIMAL_META.get(r["animal_key"], {"icon": "🐾", "name": r["animal_key"]})
            grouped.setdefault(rkey, []).append(f"{meta['icon']} `{r['count']}`")
            total_pts += int(r["count"]) * RANK_MAP[rkey]["price"]

        lines = []
        for rank in RANKS:
            if rank["key"] in grouped:
                lines.append(f"{self.bot.em(rank['emoji'])} **|** {' '.join(grouped[rank['key']])}")
        embed = discord.Embed(
            title=f"🌿 {target.display_name}'s Zoo",
            description="\n".join(lines),
            color=config.DEFAULT_COLOR,
        )
        embed.set_footer(text=f"Total Zoo Value: {fmt_num(total_pts)} cowoncy")
        await ctx.send(embed=embed)

    @commands.command(name="owodex", aliases=["dex"])
    async def owodex(self, ctx: commands.Context) -> None:
        total = sum(len(v) for v in ANIMALS.values())
        zoo = await self.bot.db.get_zoo(ctx.author.id)
        owned = len(zoo)
        embed = discord.Embed(
            title=f"📘 OwODex — {owned}/{total} discovered",
            description="Use `owo hunt` to discover animals across Common → Hidden ranks!\nOwner luck: **100%** (guaranteed elite drops).",
            color=config.ACCENT_CYAN,
        )
        await ctx.send(embed=embed)

    @commands.command(name="lootbox", aliases=["lb", "box"])
    async def lootbox(self, ctx: commands.Context, amount: int = 1) -> None:
        user = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
        n = max(1, min(10, int(amount)))
        if not is_owner(ctx.author.id) and int(user["lootboxes"]) < n:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, you don't have enough lootboxes! (`{user['lootboxes']}` left)")
            return
        if not is_owner(ctx.author.id):
            await self.bot.db.increment_field(ctx.author.id, "lootboxes", -n)

        gems = [it for it in ITEMS.values() if it["kind"] == "gem"]
        if has_full_luck(ctx.author.id, user):
            pool = [g for g in gems if g["id"] in ("057", "071", "078", "085", "056", "070", "077")]
        else:
            pool = gems

        rewards = []
        for _ in range(n):
            picked = random.choice(pool) if has_full_luck(ctx.author.id, user) else weighted_choice(pool)
            await self.bot.db.add_item(ctx.author.id, picked["id"], 1)
            rewards.append(f"{self.bot.em(picked['emoji'])} **{picked['name']}** (`{picked['id']}`)")

        e_box = self.bot.em("flootbox" if has_full_luck(ctx.author.id, user) else "box")
        await ctx.send(
            f"{e_box} **| {ctx.author.display_name}** opened **{n} lootbox(es)** and found:\n"
            + "\n".join(rewards)
        )

    @commands.command(name="crate", aliases=["wc", "weaponcrate"])
    async def crate(self, ctx: commands.Context, amount: int = 1) -> None:
        user = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
        n = max(1, min(10, int(amount)))
        if not is_owner(ctx.author.id) and int(user["weapon_crates"]) < n:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, you don't have enough weapon crates! (`{user['weapon_crates']}` left)")
            return
        if not is_owner(ctx.author.id):
            await self.bot.db.increment_field(ctx.author.id, "weapon_crates", -n)

        pool = WEAPONS[-2:] if has_full_luck(ctx.author.id, user) else WEAPONS
        got = []
        total_shards = 0
        for _ in range(n):
            wname, wrank, wpwr = random.choice(pool)
            wid = await self.bot.db.add_weapon(ctx.author.id, wname, wrank, wpwr)
            shards = 25 if has_full_luck(ctx.author.id, user) else random.randint(2, 12)
            total_shards += shards
            got.append(f"`#{wid}` ⚔️ **{wname}** ({wrank} · PWR {wpwr})")
        await self.bot.db.increment_field(ctx.author.id, "weapon_shards", total_shards)
        await ctx.send(
            f"{self.bot.em('crate')} **| {ctx.author.display_name}** opened **{n} crate(s)** and received:\n"
            + "\n".join(got)
            + f"\n{self.bot.em('weaponshard')} +{total_shards} weapon shards"
        )

    @commands.command(name="use")
    async def use_item(self, ctx: commands.Context, item_id: str) -> None:
        item_id = item_id.strip()
        if item_id not in ITEMS or ITEMS[item_id]["kind"] != "gem":
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, `{item_id}` is not a usable gem! Check `owo inv`.")
            return
        removed = await self.bot.db.remove_item(ctx.author.id, item_id, 1)
        if not removed:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, you don't own gem `{item_id}`!")
            return
        meta = ITEMS[item_id]
        await self.bot.db.set_active_gem(ctx.author.id, meta["slot"], item_id, meta["uses"])
        await ctx.send(
            f"{self.bot.em(meta['emoji'])} **| {ctx.author.display_name}** equipped **{meta['name']}** "
            f"for **{meta['uses']}** hunts!"
        )

    @commands.command(name="battle", aliases=["b", "fight"])
    async def battle(self, ctx: commands.Context, opponent: discord.Member | None = None) -> None:
        user = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
        opp_name = opponent.display_name if opponent else "Wild OwO Squad"
        full_luck = has_full_luck(ctx.author.id, user)
        win = True if full_luck else random.random() < 0.6
        await self.bot.db.increment_field(ctx.author.id, "total_battles", 1)
        await self.bot.db.mark_checklist(ctx.author.id, today_key(), "battle")

        if win:
            await self.bot.db.increment_field(ctx.author.id, "total_wins", 1)
            xp_gain = 150 if full_luck else 75
            cash_gain = 250 if full_luck else 100
            await self.bot.db.add_xp(ctx.author.id, xp_gain)
            await self.bot.db.add_cowoncy(ctx.author.id, cash_gain, ctx.author.display_name)
            await ctx.send(
                f"⚔️ **| {ctx.author.display_name}** defeated **{opp_name}**!\n"
                f"{self.bot.em('cowoncy')} **+{cash_gain}** cowoncy • **+{xp_gain} XP**"
            )
        else:
            await self.bot.db.add_xp(ctx.author.id, 25)
            await ctx.send(f"⚔️ **| {ctx.author.display_name}** lost against **{opp_name}**... (+25 XP)")

    @commands.command(name="team", aliases=["teams", "setteam"])
    async def team(self, ctx: commands.Context) -> None:
        zoo = await self.bot.db.get_zoo(ctx.author.id)
        top = sorted(zoo, key=lambda r: RANK_MAP[r["rank_key"]]["tier"], reverse=True)[:3]
        if not top:
            await ctx.send(f"**⚔️ | {ctx.author.display_name}**, hunt some animals first with `owo hunt`!")
            return
        lines = []
        for i, r in enumerate(top):
            meta = await self.bot.db.get_pet_meta(ctx.author.id, r["animal_key"])
            label = meta["nickname"] or r["animal_key"].title()
            lines.append(f"**Slot {i+1}:** {ANIMAL_META[r['animal_key']]['icon']} {label} ({RANK_MAP[r['rank_key']]['name']})")
        await ctx.send(embed=discord.Embed(title=f"⚔️ {ctx.author.display_name}'s Battle Team", description="\n".join(lines), color=config.DEFAULT_COLOR))

    @commands.command(name="pets", aliases=["pet", "db"])
    async def pets(self, ctx: commands.Context) -> None:
        zoo = await self.bot.db.get_zoo(ctx.author.id)
        if not zoo:
            await ctx.send(f"**🐾 | {ctx.author.display_name}**, you have no pets yet! Run `owo hunt`.")
            return
        top = sorted(zoo, key=lambda r: RANK_MAP[r["rank_key"]]["tier"], reverse=True)[:12]
        lines = []
        for r in top:
            meta = await self.bot.db.get_pet_meta(ctx.author.id, r["animal_key"])
            nick = f" \"{meta['nickname']}\"" if meta["nickname"] else ""
            lines.append(f"{self.bot.em(RANK_MAP[r['rank_key']]['emoji'])} {ANIMAL_META[r['animal_key']]['icon']} **{r['animal_key']}**{nick} — ×{r['count']}")
        await ctx.send(embed=discord.Embed(title=f"🐾 {ctx.author.display_name}'s Pets", description="\n".join(lines), color=config.DEFAULT_COLOR))

    @commands.command(name="weapon", aliases=["w", "weapons", "invweapon"])
    async def weapon(self, ctx: commands.Context) -> None:
        weapons = await self.bot.db.get_weapons(ctx.author.id)
        if not weapons:
            await ctx.send(f"{self.bot.em('crate')} **| {ctx.author.display_name}**, you don't own any weapons yet! Open a crate with `owo crate`.")
            return
        lines = []
        for w in weapons[:15]:
            eq = f" *(Slot {w['equipped_slot']})*" if w.get("equipped_slot") else ""
            lines.append(f"`#{w['id']}` ⚔️ **{w['weapon_name']}** Lv{w['level']} · {w['rarity']} · PWR **{w['power']}**{eq}")
        await ctx.send(embed=discord.Embed(title=f"⚔️ {ctx.author.display_name}'s Weapons", description="\n".join(lines), color=config.DEFAULT_COLOR))

    @commands.command(name="weaponshard", aliases=["ws", "shards"])
    async def weaponshard(self, ctx: commands.Context) -> None:
        user = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
        await ctx.send(f"{self.bot.em('weaponshard')} **| {ctx.author.display_name}**, you have **{fmt_num(user['weapon_shards'])}** weapon shards!")

    @commands.command(name="equip")
    async def equip(self, ctx: commands.Context, weapon_id: int, slot: int = 1) -> None:
        slot = max(1, min(3, int(slot)))
        res = await self.bot.db.equip_weapon(ctx.author.id, int(weapon_id), slot)
        if not res:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, weapon `#{weapon_id}` not found! Check `owo weapon`.")
            return
        await ctx.send(f"⚔️ **| {ctx.author.display_name}** equipped **{res['weapon_name']}** (`#{weapon_id}`) on **Slot {slot}**!")

    @commands.command(name="upgrade", aliases=["reroll"])
    async def upgrade(self, ctx: commands.Context, weapon_id: int) -> None:
        user = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
        cost = 5
        if not is_owner(ctx.author.id):
            if int(user["weapon_shards"]) < cost:
                await ctx.send(f"**🚫 | {ctx.author.display_name}**, you need **{cost}** weapon shards to upgrade!")
                return
            await self.bot.db.increment_field(ctx.author.id, "weapon_shards", -cost)
        boost = 25 if has_full_luck(ctx.author.id, user) else random.randint(6, 16)
        updated = await self.bot.db.upgrade_weapon(ctx.author.id, int(weapon_id), boost)
        if not updated:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, weapon `#{weapon_id}` not found!")
            return
        await ctx.send(
            f"{self.bot.em('weaponshard')} **| {ctx.author.display_name}** upgraded **{updated['weapon_name']}** "
            f"to **Lv{updated['level']}** (**+{boost} PWR** → **{updated['power']}** total)!"
        )

    @commands.command(name="rename", aliases=["nickname"])
    async def rename(self, ctx: commands.Context, animal: str, *, nickname: str) -> None:
        akey = animal.lower().strip()
        if akey not in ANIMAL_META:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, unknown animal `{animal}`!")
            return
        await self.bot.db.set_pet_meta(ctx.author.id, akey, nickname=nickname[:32])
        await ctx.send(f"🐾 **| {ctx.author.display_name}** renamed **{akey}** to **{nickname[:32]}**!")

    @commands.command(name="describe", aliases=["desc"])
    async def describe(self, ctx: commands.Context, animal: str, *, description: str) -> None:
        akey = animal.lower().strip()
        if akey not in ANIMAL_META:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, unknown animal `{animal}`!")
            return
        await self.bot.db.set_pet_meta(ctx.author.id, akey, description=description[:140])
        await ctx.send(f"📝 **| {ctx.author.display_name}** updated **{akey}**'s description!")

    @commands.command(name="dismantle", aliases=["salvage"])
    async def dismantle(self, ctx: commands.Context, weapon_id: int) -> None:
        removed = await self.bot.db.delete_weapon(ctx.author.id, int(weapon_id))
        if not removed:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, weapon `#{weapon_id}` not found! Check `owo weapon`.")
            return
        rarity_shards = {
            "Common": 3,
            "Uncommon": 6,
            "Rare": 12,
            "Epic": 25,
            "Mythical": 50,
            "Legendary": 100,
            "Fabled": 250,
        }
        base = rarity_shards.get(removed.get("rarity", "Common"), 5)
        gain = base + (int(removed.get("level", 1)) - 1) * 4
        total = await self.bot.db.increment_field(ctx.author.id, "weapon_shards", gain)
        await ctx.send(
            f"🔨 **| {ctx.author.display_name}** dismantled **{removed['weapon_name']}** (`#{weapon_id}`) "
            f"for {self.bot.em('weaponshard')} **+{gain} weapon shards**! (Total: **{fmt_num(total)}**)"
        )

    @commands.command(name="boss", aliases=["raid", "worldboss"])
    async def boss(self, ctx: commands.Context) -> None:
        cd = await self.bot.db.check_cooldown(ctx.author.id, "boss")
        if not is_owner(ctx.author.id) and cd > 0:
            m = int(cd) // 60 + 1
            await ctx.send(f"**⏱ | {ctx.author.display_name}**, the Boss is resting! Come back in **{m}m**.")
            return
        await self.bot.db.set_cooldown(ctx.author.id, "boss", 1800)
        user = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
        bosses = [
            ("🐉 Elder Shadow Dragon", 1200),
            ("👑 Titan Mecha-OwO", 1800),
            ("🌀 Distorted Void Phoenix", 2500),
        ]
        bname, bhp = random.choice(bosses)
        full_luck = has_full_luck(ctx.author.id, user)
        dmg = bhp if full_luck else random.randint(bhp // 3, bhp + 400)
        won = full_luck or dmg >= bhp
        await self.bot.db.increment_field(ctx.author.id, "total_battles", 1)

        if won:
            cash = 5000 if full_luck else 2000
            ess = 500 if full_luck else 150
            await self.bot.db.increment_field(ctx.author.id, "total_wins", 1)
            await self.bot.db.add_cowoncy(ctx.author.id, cash, ctx.author.display_name)
            await self.bot.db.increment_field(ctx.author.id, "huntbot_essence", ess)
            await self.bot.db.increment_field(ctx.author.id, "essence", ess)
            await self.bot.db.increment_field(ctx.author.id, "lootboxes", 1)
            await self.bot.db.increment_field(ctx.author.id, "weapon_crates", 1)
            await self.bot.db.add_xp(ctx.author.id, 300)
            embed = discord.Embed(
                title=f"⚔️ Boss Defeated — {bname}",
                description=(
                    f"**{ctx.author.display_name}** dealt **{fmt_num(dmg)}** damage and slayed the boss!\n\n"
                    f"{self.bot.em('cowoncy')} **+{fmt_num(cash)}** cowoncy\n"
                    f"{self.bot.em('essence')} **+{fmt_num(ess)}** huntbot essence\n"
                    f"{self.bot.em('box')} **+1 Lootbox** • {self.bot.em('crate')} **+1 Weapon Crate**\n"
                    f"⭐ **+300 XP**"
                ),
                color=config.SUCCESS_COLOR,
            )
        else:
            await self.bot.db.add_xp(ctx.author.id, 60)
            embed = discord.Embed(
                title=f"⚔️ Boss Escaped — {bname}",
                description=(
                    f"**{ctx.author.display_name}** dealt **{fmt_num(dmg)} / {fmt_num(bhp)}** damage, "
                    f"but the boss escaped!\n*+60 XP for fighting bravely!*"
                ),
                color=config.FAIL_COLOR,
            )
        await ctx.send(embed=embed)


async def setup(bot) -> None:
    await bot.add_cog(Animals(bot))
