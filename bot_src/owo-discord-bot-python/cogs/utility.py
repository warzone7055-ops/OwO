"""Utility cog — emoji, prefix, color, enable/disable, censor, link, guildlink, patreon, announcement, rules, suggest, shards, safe AST math, bio."""
from __future__ import annotations

import ast
import math as _math
import operator
import re
from typing import Any

import discord
from discord.ext import commands

import config
from utils import fmt_num, is_owner

_ALLOWED_BINOPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_ALLOWED_UNARY = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}
_ALLOWED_FUNCS = {
    "sqrt": _math.sqrt,
    "abs": abs,
    "round": round,
    "floor": _math.floor,
    "ceil": _math.ceil,
}
_ALLOWED_CONSTS = {
    "pi": _math.pi,
    "e": _math.e,
}


def safe_eval_math(expr: str) -> float | int:
    """Safely evaluate basic arithmetic expressions via AST (NO raw eval())."""
    cleaned = expr.strip().replace("^", "**").replace("×", "*").replace("÷", "/")
    if not cleaned or len(cleaned) > 120:
        raise ValueError("Expression must be 1–120 characters.")
    tree = ast.parse(cleaned, mode="eval")

    def _eval(node: ast.AST, depth: int = 0) -> Any:
        if depth > 16:
            raise ValueError("Expression too deeply nested.")
        if isinstance(node, ast.Expression):
            return _eval(node.body, depth + 1)
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        if isinstance(node, ast.Name) and node.id.lower() in _ALLOWED_CONSTS:
            return _ALLOWED_CONSTS[node.id.lower()]
        if isinstance(node, ast.UnaryOp) and type(node.op) in _ALLOWED_UNARY:
            return _ALLOWED_UNARY[type(node.op)](_eval(node.operand, depth + 1))
        if isinstance(node, ast.BinOp) and type(node.op) in _ALLOWED_BINOPS:
            left = _eval(node.left, depth + 1)
            right = _eval(node.right, depth + 1)
            if isinstance(node.op, ast.Pow) and abs(right) > 100:
                raise ValueError("Exponent too large (max ±100).")
            if isinstance(node.op, (ast.Div, ast.FloorDiv, ast.Mod)) and right == 0:
                raise ValueError("Cannot divide by zero.")
            res = _ALLOWED_BINOPS[type(node.op)](left, right)
            if isinstance(res, (int, float)) and abs(res) > 1e18:
                raise ValueError("Result exceeds safe limit.")
            return res
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            fn = _ALLOWED_FUNCS.get(node.func.id.lower())
            if not fn or len(node.args) != 1 or node.keywords:
                raise ValueError(f"Unsupported function: {node.func.id}")
            arg = _eval(node.args[0], depth + 1)
            return fn(arg)
        raise ValueError("Unsupported syntax in math expression.")

    result = _eval(tree)
    if isinstance(result, float) and result.is_integer():
        return int(result)
    return result


class RulesView(discord.ui.View):
    def __init__(self, bot) -> None:
        super().__init__(timeout=180)
        self.bot = bot

    @discord.ui.button(label="I Agree", emoji="👍", style=discord.ButtonStyle.success)
    async def agree(self, interaction: discord.Interaction, _btn: discord.ui.Button) -> None:
        count = await self.bot.db.set_rules_agreement(interaction.user.id, True)
        await interaction.response.send_message(
            f"OwO what's this? You agreed to the rules! <3 (*{fmt_num(count)} users agreed*)",
            ephemeral=True,
        )

    @discord.ui.button(label="Disagree", emoji="⚠️", style=discord.ButtonStyle.secondary)
    async def disagree(self, interaction: discord.Interaction, _btn: discord.ui.Button) -> None:
        await self.bot.db.set_rules_agreement(interaction.user.id, False)
        await interaction.response.send_message(
            "UwU you disagreed! You still have to follow these rules though! c:<",
            ephemeral=True,
        )


class Utility(commands.Cog):
    def __init__(self, bot) -> None:
        self.bot = bot

    @commands.command(name="emoji", aliases=["steal", "addemoji"])
    async def emoji(self, ctx: commands.Context, name: str = "cowoncy") -> None:
        tag = self.bot.em(name.lower().strip())
        await ctx.send(f"😄 **| Official Emoji `{name}`:** {tag}\n`{tag}`")

    @commands.command(name="prefix")
    async def prefix(self, ctx: commands.Context, new_prefix: str | None = None) -> None:
        if not ctx.guild:
            await ctx.send("Default prefix: `owo` or `o`")
            return
        if not new_prefix:
            cur = await self.bot.db.get_guild_prefix(ctx.guild.id) or "owo"
            await ctx.send(f"⚙️ **|** Current server prefix: **`{cur}`**")
            return
        if not (ctx.author.guild_permissions.manage_guild or is_owner(ctx.author.id)):
            await ctx.send("**🚫 |** You need **Manage Server** permission to change the prefix!")
            return
        clean = new_prefix.strip()[:8]
        await self.bot.db.set_guild_prefix(ctx.guild.id, clean)
        await ctx.send(f"✅ **|** Server prefix updated to **`{clean}`**!")

    @commands.command(name="color", aliases=["colour"])
    async def color(self, ctx: commands.Context, hex_code: str = "#7dbceb") -> None:
        clean = hex_code.strip().lstrip("#")
        if not re.fullmatch(r"[0-9a-fA-F]{6}", clean):
            await ctx.send("**🚫 |** Please provide a valid 6-digit hex color like `#7dbceb`!")
            return
        val = f"#{clean.lower()}"
        await self.bot.db.set_user_pref(ctx.author.id, "profile_color", val)
        embed = discord.Embed(title="🎨 Profile Color Updated", description=f"Set to `{val}`", color=int(clean, 16))
        await ctx.send(embed=embed)

    @commands.command(name="enable", aliases=["disable"])
    async def enable_disable(self, ctx: commands.Context, command_name: str) -> None:
        if not ctx.guild:
            return
        if not (ctx.author.guild_permissions.manage_guild or is_owner(ctx.author.id)):
            await ctx.send("**🚫 |** You need **Manage Server** permission!")
            return
        enabling = ctx.invoked_with.lower() == "enable"
        disabled = await self.bot.db.set_command_enabled(ctx.guild.id, command_name, enabling)
        state = "enabled" if enabling else "disabled"
        await ctx.send(f"⚙️ **|** Command `{command_name}` is now **{state}**! (Disabled list: `{len(disabled)}`)")

    @commands.command(name="censor", aliases=["uncensor"])
    async def censor(self, ctx: commands.Context) -> None:
        if not ctx.guild:
            return
        if not (ctx.author.guild_permissions.manage_guild or is_owner(ctx.author.id)):
            await ctx.send("**🚫 |** You need **Manage Server** permission!")
            return
        enabling = ctx.invoked_with.lower() != "uncensor"
        await self.bot.db.set_guild_censor(ctx.guild.id, enabling)
        await ctx.send(f"🛡️ **|** Content filter is now **{'ON' if enabling else 'OFF'}** for this server.")

    # ===== Official Screenshot 4 Utility commands =====
    @commands.command(name="link", aliases=["invite"])
    async def link(self, ctx: commands.Context) -> None:
        embed = discord.Embed(
            title="OwO! Click me to invite me to your server!",
            url=config.INVITE_URL,
            color=config.DEFAULT_COLOR,
        )
        if self.bot.user:
            embed.set_thumbnail(url=self.bot.user.display_avatar.url)
        await ctx.send(embed=embed)

    @commands.command(name="guildlink")
    async def guildlink(self, ctx: commands.Context) -> None:
        await ctx.send(
            f"**{self.bot.em('owo', '🐾')} |** Come join our discord to ask for help or just have fun!\n"
            f"**|** {config.SUPPORT_GUILD_URL}"
        )

    @commands.command(name="patreon", aliases=["donate", "support", "supporter"])
    async def patreon(self, ctx: commands.Context) -> None:
        embed = discord.Embed(
            title="💖 Support OwO Bot",
            description=(
                "Donate to OwO Bot to help support its growth! Any donations come with special perks and supporter cosmetics.\n\n"
                f"🔗 [Become a Patron]({config.PATREON_URL})\n"
                f"💬 [Support Server]({config.SUPPORT_GUILD_URL})"
            ),
            color=config.DEFAULT_COLOR,
        )
        await ctx.send(embed=embed)

    @commands.command(name="announcement", aliases=["announce", "changelog", "announcements"])
    async def announcement(self, ctx: commands.Context) -> None:
        embed = discord.Embed(
            description=config.LATEST_ANNOUNCEMENT,
            color=config.DEFAULT_COLOR,
        )
        embed.set_author(
            name=f"{ctx.author.display_name}, here is the latest announcement!",
            icon_url=ctx.author.display_avatar.url,
        )
        await ctx.send(embed=embed)

    @commands.command(name="rules", aliases=["rule"])
    async def rules(self, ctx: commands.Context) -> None:
        agreed = await self.bot.db.get_rules_agreement(ctx.author.id)
        count = await self.bot.db.get_rules_agree_count()
        extra = (
            "\n\n*Clicking on the button means you will follow the rules and acknowledge the consequences*"
            if agreed is None
            else (
                "\n\nOwO what's this? You already agreed to these rules! <3"
                if agreed
                else "\n\nUwU you disagreed! You still have to follow these rules though! c:<"
            )
        )
        desc = (
            "•  Any actions performed to gain an unfair advantage over other users are explicitly against the rules. "
            "This includes but not limited to:\n├> Using macros/scripts for any commands\n└> Using multiple accounts for any reason\n\n"
            "•  Do **not** use any exploits and report any found in the bot\n\n"
            "•  You can **not** sell/trade cowoncy or any bot goods for anything outside of the bot\n\n"
            f"•  If you have any questions come ask us in our [server]({config.SUPPORT_GUILD_URL})!\n\n"
            f"[Privacy Policy]({config.PRIVACY_URL})   **-**   [Terms of Service]({config.TOS_URL})"
            + extra
        )
        embed = discord.Embed(
            title="Failure to follow these rules will result in a ban and/or account reset!",
            description=desc,
            color=config.DEFAULT_COLOR,
        )
        embed.set_author(
            name="OwO Bot Rules",
            icon_url=self.bot.user.display_avatar.url if self.bot.user else None,
        )
        embed.set_footer(text=f"{fmt_num(count)} Users agreed")
        await ctx.send(embed=embed, view=RulesView(self.bot))

    @commands.command(name="suggest")
    async def suggest(self, ctx: commands.Context, *, message: str = "") -> None:
        clean = message.strip()
        if not clean:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, you need to add a message silly!")
            return
        if len(clean) > 1500:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, messages must be under 1500 characters!")
            return
        sid = await self.bot.db.save_suggestion(
            ctx.author.id,
            ctx.guild.id if ctx.guild else None,
            clean,
        )
        embed = discord.Embed(
            title=f"💡 Suggestion #{sid} Saved",
            description=clean,
            color=config.DEFAULT_COLOR,
        )
        embed.set_footer(text=f"Submitted by {ctx.author.display_name}")
        await ctx.send(embed=embed)

    @commands.command(name="shards", aliases=["shard"])
    async def shards(self, ctx: commands.Context) -> None:
        ping_ms = round(self.bot.latency * 1000)
        lines = [
            "```md",
            "Shard  Guilds  Ping    Status",
            f"[0]    {len(self.bot.guilds):<6}  {ping_ms:<5}ms READY",
            "```",
        ]
        embed = discord.Embed(
            title="🛰️ Bot Shards",
            description="\n".join(lines),
            color=config.DEFAULT_COLOR,
        )
        await ctx.send(embed=embed)

    @commands.command(name="math", aliases=["calc"])
    async def math_cmd(self, ctx: commands.Context, *, expression: str = "") -> None:
        if not expression.strip():
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, enter an expression like `owo math (10 + 5) * 4`!")
            return
        try:
            ans = safe_eval_math(expression)
        except Exception as exc:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, invalid expression: {exc}")
            return
        if isinstance(ans, float):
            formatted = f"{ans:,.6f}".rstrip("0").rstrip(".")
        else:
            formatted = fmt_num(ans)
        await ctx.send(f"🧮 **| {ctx.author.display_name}**, `{expression.strip()}` = **`{formatted}`**")

    @commands.command(name="bio", aliases=["setbio"])
    async def bio(self, ctx: commands.Context, *, text: str | None = None) -> None:
        if not text:
            user = await self.bot.db.ensure_user(ctx.author.id, ctx.author.display_name)
            await ctx.send(f"📝 **| {ctx.author.display_name}'s Bio:** {user['bio']}")
            return
        await self.bot.db.update_field(ctx.author.id, "bio", text[:160])
        await ctx.send(f"📝 **| {ctx.author.display_name}** updated their profile bio!")


async def setup(bot) -> None:
    await bot.add_cog(Utility(bot))
