"""Rankings cog — EXACT pixel/text match for official OwO Bot `owo top` & `owo my` embeds (Screenshots 1 & 2)."""
from __future__ import annotations

import math
import time
from typing import Any, Dict, List, Tuple

import discord
from discord.ext import commands

import config
from utils import fmt_num

PER_PAGE = 10

BOARDS: Dict[str, Dict[str, str]] = {
    "huntbot": {
        "column": "huntbot_essence",
        "emoji": "🤖",
        "title": "Global Huntbot Leaderboard",
        "desc": "Leaderboard for the total animal essence within your huntbot.",
        "user_label": "Total Essence",
        "row_label": "total essence",
        "rank_badge": "Huntbot Rank: 🤖",
    },
    "cowoncy": {
        "column": "cowoncy",
        "emoji": "💰",
        "title": "Global Cowoncy Leaderboard",
        "desc": "Leaderboard for the richest players across all servers.",
        "user_label": "Total Cowoncy",
        "row_label": "cowoncy",
        "rank_badge": "Wallet Rank: 💰",
    },
    "zoo": {
        "column": "total_hunts",
        "emoji": "🌿",
        "title": "Global Zoo Leaderboard",
        "desc": "Leaderboard for total animals hunted and caught.",
        "user_label": "Total Hunts",
        "row_label": "total hunts",
        "rank_badge": "Zoo Rank: 🌿",
    },
    "level": {
        "column": "xp",
        "emoji": "⭐",
        "title": "Global Level Leaderboard",
        "desc": "Leaderboard for highest experience points and level.",
        "user_label": "Total XP",
        "row_label": "total xp",
        "rank_badge": "Level Rank: ⭐",
    },
    "cookies": {
        "column": "cookies",
        "emoji": "🍪",
        "title": "Global Cookie Leaderboard",
        "desc": "Leaderboard for the most cookies received from friends.",
        "user_label": "Total Cookies",
        "row_label": "cookies",
        "rank_badge": "Cookie Rank: 🍪",
    },
    "pray": {
        "column": "pray_points",
        "emoji": "🙏",
        "title": "Global Luck / Pray Leaderboard",
        "desc": "Leaderboard for accumulated luck and pray points.",
        "user_label": "Luck Points",
        "row_label": "luck points",
        "rank_badge": "Luck Rank: 🙏",
    },
    "shards": {
        "column": "weapon_shards",
        "emoji": "💎",
        "title": "Global Weapon Shard Leaderboard",
        "desc": "Leaderboard for total weapon shards dismantled and collected.",
        "user_label": "Total Shards",
        "row_label": "weapon shards",
        "rank_badge": "Shard Rank: 💎",
    },
    "battle": {
        "column": "total_wins",
        "emoji": "⚔️",
        "title": "Global Battle Leaderboard",
        "desc": "Leaderboard for total battle victories.",
        "user_label": "Total Wins",
        "row_label": "battle wins",
        "rank_badge": "Battle Rank: ⚔️",
    },
}

BOARD_ALIASES: Dict[str, str] = {
    "huntbot": "huntbot",
    "hb": "huntbot",
    "autohunt": "huntbot",
    "ah": "huntbot",
    "essence": "huntbot",
    "cowoncy": "cowoncy",
    "cash": "cowoncy",
    "money": "cowoncy",
    "c": "cowoncy",
    "m": "cowoncy",
    "zoo": "zoo",
    "z": "zoo",
    "hunt": "zoo",
    "hunts": "zoo",
    "level": "level",
    "lvl": "level",
    "xp": "level",
    "cookie": "cookies",
    "cookies": "cookies",
    "rep": "cookies",
    "r": "cookies",
    "pray": "pray",
    "luck": "pray",
    "curse": "pray",
    "shard": "shards",
    "shards": "shards",
    "ws": "shards",
    "battle": "battle",
    "wins": "battle",
    "streak": "battle",
}


def resolve_board(raw: str | None) -> str:
    if not raw:
        return "huntbot"
    return BOARD_ALIASES.get(raw.lower().strip(), "huntbot")


def format_rank_prefix(rank_num: int) -> str:
    if rank_num == 1:
        return "🥇"
    if rank_num == 2:
        return "🥈"
    if rank_num == 3:
        return "🥉"
    return f"**{rank_num:,}.**"


def calc_top_percent(rank: int, total: int) -> float:
    safe_total = max(1, total)
    return min(100.0, (max(1, rank) / safe_total) * 100.0)


def build_leaderboard_embed(
    board_key: str,
    user: discord.abc.User,
    rank: int,
    total_players: int,
    user_value: int,
    rows: List[Dict[str, Any]],
    page: int,
    total_pages: int,
    updated_ts: float,
) -> discord.Embed:
    meta = BOARDS[board_key]
    top_pct = calc_top_percent(rank, total_players)
    elapsed = max(0, int(time.time() - updated_ts))
    ago = f"{elapsed} seconds ago" if elapsed < 60 else f"{elapsed // 60}m ago"

    stats_text = (
        f"**User:** @{user.name}\n"
        f"**Rank:** #{fmt_num(rank)} *(Top {top_pct:.1f}%)*\n"
        f"**{meta['user_label']}:** {fmt_num(user_value)}\n"
        f"**{meta['rank_badge']}**"
    )

    start_idx = (page - 1) * PER_PAGE
    ranking_lines: List[str] = []
    for offset, row in enumerate(rows, 1):
        r_num = start_idx + offset
        uname = (row.get("username") or f"user_{row['user_id']}").lstrip("@")
        val = int(row.get("value") or 0)
        ranking_lines.append(
            f"{format_rank_prefix(r_num)} @{uname}\n"
            f"   {meta['row_label']}: `{fmt_num(val)}`"
        )

    rankings_body = "\n".join(ranking_lines) if ranking_lines else "No players ranked yet!"
    if len(rankings_body) > 1020:
        rankings_body = rankings_body[:1015] + "..."

    embed = discord.Embed(
        title=f"{meta['emoji']} {meta['title']}",
        description=meta["desc"],
        color=config.DEFAULT_COLOR,
    )
    embed.add_field(name="📊 Your Current Stats", value=stats_text, inline=False)
    embed.add_field(name="🏆 Rankings", value=rankings_body, inline=False)
    embed.set_footer(text=f"Last updated: {ago} • Total players: {fmt_num(total_players)} • Page {page}/{total_pages}")
    return embed


class LeaderboardSelect(discord.ui.Select):
    def __init__(self, current_key: str) -> None:
        options = [
            discord.SelectOption(
                label=f"{meta['title']}",
                value=key,
                emoji=meta["emoji"],
                description=meta["desc"][:90],
                default=(key == current_key),
            )
            for key, meta in BOARDS.items()
        ]
        super().__init__(
            placeholder="Select a leaderboard...",
            min_values=1,
            max_values=1,
            options=options,
            row=0,
        )

    async def callback(self, interaction: discord.Interaction) -> None:
        view: LeaderboardView = self.view  # type: ignore[assignment]
        view.board_key = self.values[0]
        view.page = 1
        await view.refresh(interaction)


class LeaderboardView(discord.ui.View):
    def __init__(
        self,
        bot,
        author: discord.abc.User,
        board_key: str = "huntbot",
        page: int = 1,
        total_pages: int = 1,
    ) -> None:
        super().__init__(timeout=180)
        self.bot = bot
        self.author = author
        self.board_key = board_key
        self.page = page
        self.total_pages = max(1, total_pages)
        self.updated_ts = time.time()
        self.message: discord.Message | None = None
        self._build_components()

    def _build_components(self) -> None:
        self.clear_items()
        self.add_item(LeaderboardSelect(self.board_key))

        # Row 1: quick jump buttons matching Screenshots 1 & 2 ("My Rank" / "Top")
        my_btn = discord.ui.Button(label="My Rank", emoji="👤", style=discord.ButtonStyle.secondary, row=1)
        top_btn = discord.ui.Button(label="Top", emoji="📊", style=discord.ButtonStyle.secondary, row=1)

        async def _my_cb(inter: discord.Interaction) -> None:
            col = BOARDS[self.board_key]["column"]
            rank, _total, _val = await self.bot.db.get_user_rank(self.author.id, col)
            self.page = max(1, math.ceil(rank / PER_PAGE))
            await self.refresh(inter)

        async def _top_cb(inter: discord.Interaction) -> None:
            self.page = 1
            await self.refresh(inter)

        my_btn.callback = _my_cb
        top_btn.callback = _top_cb
        self.add_item(my_btn)
        self.add_item(top_btn)

        # Row 2: pagination controls matching Screenshots 1 & 2 (<<  <  page/total  >  >>)
        first_btn = discord.ui.Button(label="«", style=discord.ButtonStyle.secondary, disabled=(self.page <= 1), row=2)
        prev_btn = discord.ui.Button(label="‹", style=discord.ButtonStyle.secondary, disabled=(self.page <= 1), row=2)
        mid_btn = discord.ui.Button(
            label=f"{self.page}/{self.total_pages}",
            style=discord.ButtonStyle.secondary,
            disabled=True,
            row=2,
        )
        next_btn = discord.ui.Button(
            label="›",
            style=discord.ButtonStyle.secondary,
            disabled=(self.page >= self.total_pages),
            row=2,
        )
        last_btn = discord.ui.Button(
            label="»",
            style=discord.ButtonStyle.secondary,
            disabled=(self.page >= self.total_pages),
            row=2,
        )

        async def _first_cb(inter: discord.Interaction) -> None:
            self.page = 1
            await self.refresh(inter)

        async def _prev_cb(inter: discord.Interaction) -> None:
            self.page = max(1, self.page - 1)
            await self.refresh(inter)

        async def _next_cb(inter: discord.Interaction) -> None:
            self.page = min(self.total_pages, self.page + 1)
            await self.refresh(inter)

        async def _last_cb(inter: discord.Interaction) -> None:
            self.page = self.total_pages
            await self.refresh(inter)

        first_btn.callback = _first_cb
        prev_btn.callback = _prev_cb
        next_btn.callback = _next_cb
        last_btn.callback = _last_cb
        for b in (first_btn, prev_btn, mid_btn, next_btn, last_btn):
            self.add_item(b)

    async def interaction_check(self, interaction: discord.Interaction) -> bool:
        if interaction.user.id != self.author.id:
            await interaction.response.send_message(
                "**🚫 |** Run `owo top` or `owo my` yourself to browse the leaderboard!",
                ephemeral=True,
            )
            return False
        return True

    async def render_embed(self) -> Tuple[discord.Embed, int]:
        col = BOARDS[self.board_key]["column"]
        rank, total_players, user_value = await self.bot.db.get_user_rank(self.author.id, col)
        total_pages = max(1, math.ceil(total_players / PER_PAGE))
        rows, total_players, clamped = await self.bot.db.get_leaderboard_page(col, self.page, PER_PAGE)
        self.page = clamped
        self.total_pages = total_pages
        embed = build_leaderboard_embed(
            self.board_key,
            self.author,
            rank,
            total_players,
            user_value,
            rows,
            self.page,
            self.total_pages,
            self.updated_ts,
        )
        return embed, total_pages

    async def refresh(self, interaction: discord.Interaction) -> None:
        self.updated_ts = time.time()
        embed, _ = await self.render_embed()
        self._build_components()
        await interaction.response.edit_message(embed=embed, view=self)

    async def on_timeout(self) -> None:
        for child in self.children:
            if isinstance(child, (discord.ui.Button, discord.ui.Select)):
                child.disabled = True
        if self.message:
            try:
                await self.message.edit(view=self)
            except Exception:
                pass


class Rankings(commands.Cog):
    def __init__(self, bot) -> None:
        self.bot = bot

    async def _send_board(self, ctx: commands.Context, board_arg: str | None, jump_to_self: bool) -> None:
        await self.bot.db.ensure_user(ctx.author.id, ctx.author.name)
        key = resolve_board(board_arg)
        col = BOARDS[key]["column"]
        page = 1
        if jump_to_self:
            rank, _total, _val = await self.bot.db.get_user_rank(ctx.author.id, col)
            page = max(1, math.ceil(rank / PER_PAGE))
        view = LeaderboardView(self.bot, ctx.author, board_key=key, page=page)
        embed, total_pages = await view.render_embed()
        view.total_pages = total_pages
        view._build_components()
        msg = await ctx.send(embed=embed, view=view)
        view.message = msg

    @commands.command(name="top", aliases=["rank", "ranking", "leaderboard", "lbtop"])
    async def top(self, ctx: commands.Context, category: str | None = None) -> None:
        await self._send_board(ctx, category, jump_to_self=False)

    @commands.command(name="my", aliases=["me", "guild"])
    async def my(self, ctx: commands.Context, category: str | None = None) -> None:
        await self._send_board(ctx, category, jump_to_self=True)


async def setup(bot) -> None:
    await bot.add_cog(Rankings(bot))
