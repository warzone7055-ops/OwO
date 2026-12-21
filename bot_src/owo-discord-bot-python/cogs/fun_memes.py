"""Fun, Official Meme Templates, & EXACT Screenshots 3/4 Help cog."""
from __future__ import annotations

import io
import random
from typing import Dict, Tuple

import discord
from discord.ext import commands
from PIL import Image, ImageDraw, ImageFont

import config
from game_data import EIGHT_BALL_REPLIES
from utils import fmt_num, owoify

# Exact per-command metadata for `owo help {command}`
COMMAND_HELP: Dict[str, Tuple[str, str, str, str]] = {
    # (syntax, description, aliases, example)
    # Rankings
    "top": ("owo top [category]", "Displays the interactive global leaderboard with dropdown & pagination!", "rank, ranking, leaderboard", "owo top huntbot"),
    "my": ("owo my [category]", "Jumps the interactive leaderboard straight to your exact rank & page!", "me, guild", "owo my cowoncy"),
    # Economy
    "cowoncy": ("owo cowoncy [@user]", "Check your or someone else's cowoncy balance!", "cash, money, bal, balance", "owo cowoncy"),
    "cash": ("owo cash [@user]", "Check your or someone else's cowoncy balance!", "cowoncy, money, bal", "owo cash"),
    "give": ("owo give @user <amount>", "Send cowoncy to another user! (Owner 1551543508991611075 has unlimited send.)", "send, pay", "owo give @user 500"),
    "daily": ("owo daily", "Claim your daily cowoncy reward and keep your streak alive!", "—", "owo daily"),
    "vote": ("owo vote", "Claim bonus lootbox, weapon crate, and cowoncy!", "claim", "owo vote"),
    "claim": ("owo claim", "Claim bonus lootbox, weapon crate, and cowoncy!", "vote", "owo claim"),
    "quest": ("owo quest", "View your active daily quests and rewards!", "—", "owo quest"),
    "checklist": ("owo checklist", "View your daily checklist progress!", "cl", "owo checklist"),
    "shop": ("owo shop", "Browse rings and items available for purchase!", "store", "owo shop"),
    "buy": ("owo buy <id> [amount]", "Purchase an item or ring from the OwO Shop!", "—", "owo buy 1"),
    # Animals
    "zoo": ("owo zoo [@user]", "View all animals collected in your zoo and total value!", "z", "owo zoo"),
    "hunt": ("owo hunt", "Spend 5 cowoncy to hunt random animals across Common → Hidden ranks!", "h", "owo hunt"),
    "sell": ("owo sell <all|rank|animal>", "Sell animals from your zoo for cowoncy!", "—", "owo sell common"),
    "sacrifice": ("owo sacrifice <all|rank|animal>", "Sacrifice animals from your zoo for animal essence!", "sac", "owo sac common"),
    "battle": ("owo battle [@user]", "Battle wild squads or another user with your team!", "b, fight", "owo battle"),
    "inv": ("owo inv", "Inspect your lootboxes, crates, gems, rings, and active buffs!", "inventory, items", "owo inv"),
    "equip": ("owo equip <weapon_id> [slot]", "Equip a weapon into a battle slot (1–3)!", "—", "owo equip 1 1"),
    "autohunt": ("owo autohunt [amount]", "Send HuntBot to catch animals and earn HuntBot essence!", "ah, huntbot, hb", "owo autohunt 10"),
    "owodex": ("owo owodex", "View your discovered animal progress across all ranks!", "dex", "owo owodex"),
    "lootbox": ("owo lootbox [amount]", "Open lootboxes to pull Hunting/Empowering/Lucky gems!", "lb, box", "owo lootbox 1"),
    "crate": ("owo crate [amount]", "Open weapon crates to unlock weapons and shards!", "wc, weaponcrate", "owo crate 1"),
    "team": ("owo team", "Display your strongest 3-pet battle team!", "teams, setteam", "owo team"),
    "weapon": ("owo weapon", "List all weapons in your armory!", "w, weapons", "owo weapon"),
    "rename": ("owo rename <animal> <nickname>", "Give a custom nickname to an animal in your zoo!", "nickname", "owo rename dog Shiba"),
    "dismantle": ("owo dismantle <weapon_id>", "Dismantle a weapon into weapon shards!", "salvage", "owo dismantle 1"),
    "boss": ("owo boss", "Challenge an OwO World Raid Boss for massive loot & essence!", "raid, worldboss", "owo boss"),
    "use": ("owo use <gem_id>", "Equip a gem from your inventory for upcoming hunts!", "—", "owo use 051"),
    "upgrade": ("owo upgrade <weapon_id>", "Spend weapon shards to level up and boost a weapon!", "reroll", "owo upgrade 1"),
    "describe": ("owo describe <animal> <text>", "Set a description for a pet in your zoo!", "desc", "owo describe dog Good boy"),
    # Gambling
    "slots": ("owo slots <bet>", "Spin the OwO slot machine! (Owner gets 100% win rate.)", "s, slot", "owo slots 100"),
    "coinflip": ("owo coinflip <bet> [h|t]", "Flip a coin to double your bet!", "cf, flip", "owo cf 100 h"),
    "lottery": ("owo lottery [amount]", "Enter the shared server lottery pool!", "lotto", "owo lottery 500"),
    "blackjack": ("owo blackjack <bet>", "Play Blackjack against the dealer!", "bj", "owo bj 100"),
    "snailgarden": ("owo snailgarden <bet>", "Bet on the OwO snail race!", "sg, snail", "owo sg 100"),
    "mines": ("owo mines <bet>", "Avoid mines and cash out winnings!", "mine", "owo mines 100"),
    "highlow": ("owo highlow <bet>", "Guess higher or lower than the hidden number!", "hl", "owo hl 100"),
    "dice": ("owo dice <bet>", "Roll dice against the house!", "—", "owo dice 100"),
    # Fun
    "8b": ("owo 8b <question>", "Ask the magic 8-ball anything!", "8ball", "owo 8b Will I get a hidden?"),
    "8ball": ("owo 8ball <question>", "Ask the magic 8-ball anything!", "8b", "owo 8ball Am I lucky?"),
    "define": ("owo define <word>", "Look up a word's definition on Wiktionary!", "def", "owo define wholesome"),
    "gif": ("owo gif <query>", "Search reaction GIFs on Tenor!", "img", "owo gif anime"),
    "pic": ("owo pic <query>", "Search cute anime pics & GIFs!", "—", "owo pic neko"),
    "translate": ("owo translate <lang> <text>", "Translate text (supports `owo` language natively)!", "listlang", "owo translate owo Hello friend"),
    "roll": ("owo roll [sides]", "Roll a die with 2–1000 sides!", "—", "owo roll 20"),
    "choose": ("owo choose <opt1> | <opt2>", "Let OwO choose between multiple options!", "pick", "owo choose pizza | sushi"),
    "bell": ("owo bell", "Ring the strength test bell!", "strengthtest", "owo bell"),
    # Social
    "cookie": ("owo cookie @user", "Send a tasty cookie to a friend!", "rep", "owo cookie @user"),
    "ship": ("owo ship <name1> [name2]", "Check compatibility between two users!", "combine", "owo ship @a @b"),
    "pray": ("owo pray [@user]", "Pray for +1 luck point (Owner always 100%!).", "bless", "owo pray"),
    "curse": ("owo curse @user", "Curse a user (-1 luck point; Owner is immune!).", "—", "owo curse @user"),
    "marry": ("owo marry @user [ring_id]", "Propose marriage using a ring from `owo shop`!", "propose", "owo marry @user 1"),
    "emoji": ("owo emoji <name>", "Preview and grab the Discord tag for any official OwO emoji!", "steal, addemoji", "owo emoji cowoncy"),
    "profile": ("owo profile [@user]", "View your OwO profile card, luck, level, and stats!", "p", "owo profile"),
    "level": ("owo level [@user]", "Check current level and XP!", "lvl, xp", "owo level"),
    "wallpaper": ("owo wallpaper <name>", "Customize your profile wallpaper!", "bg, background", "owo wallpaper Sakura"),
    "owoify": ("owo owoify <text>", "Turn any text into OwO-speak!", "owo", "owo owoify Hello world"),
    "avatar": ("owo avatar [@user]", "Display a user's full-size avatar, ID, and role color!", "av, user", "owo avatar @user"),
    # Memes
    "spongebobchicken": ("owo spongebobchicken <text>", "Mock text with the SpongeBob chicken meme!", "mock, chicken", "owo spongebobchicken really"),
    "slapcar": ("owo slapcar <top> | <bottom>", "Generate a Car Salesman slap meme!", "—", "owo slapcar This bot | So many OwOs"),
    "isthisa": ("owo isthisa <text>", "Generate an 'Is this a pigeon?' meme!", "—", "owo isthisa a bug?"),
    "drake": ("owo drake <no> | <yes>", "Generate a Drake preference meme!", "—", "owo drake Old bot | OwO Master"),
    "distractedbf": ("owo distractedbf <new> | <old>", "Generate a Distracted Boyfriend meme!", "—", "owo distractedbf Games | Sleep"),
    "communismcat": ("owo communismcat <text>", "Generate a Communism Cat meme!", "communism", "owo communismcat OUR cowoncy"),
    "eject": ("owo eject [@user]", "Eject someone into space (Among Us style)!", "—", "owo eject @user"),
    "emergencymeeting": ("owo emergencymeeting", "Call an emergency meeting!", "emergency", "owo emergencymeeting"),
    "headpat": ("owo headpat [@user]", "Generate a cute headpat embed/image for a user!", "—", "owo headpat @user"),
    "tradeoffer": ("owo tradeoffer <receive> | <give>", "Generate a Trade Offer meme!", "—", "owo tradeoffer Animals | Captchas"),
    "waddle": ("owo waddle [@user]", "Waddle someone's avatar with a cute penguin waddle!", "—", "owo waddle @user"),
    # Utility
    "ping": ("owo ping", "Check the bot's gateway latency!", "—", "owo ping"),
    "stats": ("owo stats", "Show global bot statistics and current guild info!", "stat, info", "owo stats"),
    "link": ("owo link", "Get the bot invite link to add OwO to another server!", "invite", "owo link"),
    "guildlink": ("owo guildlink", "Get the official OwO Bot support server invite!", "—", "owo guildlink"),
    "disable": ("owo disable <cmd>", "Disable a command in this server (Manage Server).", "—", "owo disable slots"),
    "enable": ("owo enable <cmd>", "Re-enable a command in this server (Manage Server).", "—", "owo enable slots"),
    "censor": ("owo censor", "Enable content filter in this server (Manage Server).", "uncensor", "owo censor"),
    "patreon": ("owo patreon", "View supporter perks and donation info!", "donate, support, supporter", "owo patreon"),
    "announcement": ("owo announcement", "Read the latest OwO Bot announcement!", "announce, changelog", "owo announcement"),
    "rules": ("owo rules", "Display OwO Bot rules with Agree/Disagree buttons!", "rule", "owo rules"),
    "suggest": ("owo suggest <idea>", "Submit a feature suggestion saved to SQLite!", "—", "owo suggest Add fishing mini-game"),
    "shards": ("owo shards", "Show shard latency and status overview!", "shard", "owo shards"),
    "math": ("owo math <expression>", "Safely calculate math expressions (no eval)!", "calc", "owo math (25 + 15) * 4"),
    "color": ("owo color <#hex>", "Customize your profile embed hex color!", "colour", "owo color #7dbceb"),
    "prefix": ("owo prefix [new_prefix]", "View or change the server command prefix!", "—", "owo prefix o!"),
    "bio": ("owo bio [text]", "View or update your profile bio!", "setbio", "owo bio OwO master"),
}


def _load_font(size: int) -> ImageFont.ImageFont:
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
        "arial.ttf",
    ):
        try:
            return ImageFont.truetype(path, size=size)
        except Exception:
            continue
    return ImageFont.load_default()


def _render_meme(template_name: str, top_text: str, bottom_text: str = "") -> io.BytesIO:
    path = config.MEMES_DIR / template_name
    img = Image.open(path).convert("RGB")
    draw = ImageDraw.Draw(img)
    w, h = img.size
    font = _load_font(max(20, w // 18))

    def draw_outlined(text: str, xy: tuple[int, int], fill="white", stroke="black") -> None:
        draw.multiline_text(xy, text, font=font, fill=fill, stroke_width=2, stroke_fill=stroke)

    if template_name == "drake.jpg":
        draw.multiline_text((w // 2 + 24, h // 6), top_text[:60], font=font, fill="black")
        draw.multiline_text((w // 2 + 24, (h * 2) // 3), bottom_text[:60], font=font, fill="black")
    elif template_name == "tradeoffer.jpg":
        draw_outlined(top_text[:55], (max(12, w // 12), h // 3), fill="white", stroke="black")
        draw_outlined(bottom_text[:55], (w // 2 + 12, h // 3), fill="white", stroke="black")
    elif template_name == "communism.png":
        draw.multiline_text((16, 48), top_text[:60], font=font, fill="black")
    else:
        draw_outlined(top_text[:60], (24, 24), fill="white", stroke="black")
        if bottom_text:
            draw_outlined(bottom_text[:60], (24, h - 72), fill="white", stroke="black")

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf


class FunMemes(commands.Cog):
    def __init__(self, bot) -> None:
        self.bot = bot

    @commands.command(name="owoify", aliases=["owo"])
    async def owoify_cmd(self, ctx: commands.Context, *, text: str) -> None:
        await ctx.send(owoify(text)[:1900])

    @commands.command(name="8ball", aliases=["8b"])
    async def eight_ball(self, ctx: commands.Context, *, question: str) -> None:
        await ctx.send(f"🎱 **| {ctx.author.display_name}**, {question}\n> **{random.choice(EIGHT_BALL_REPLIES)}**")

    @commands.command(name="choose", aliases=["pick"])
    async def choose(self, ctx: commands.Context, *, options: str) -> None:
        parts = [p.strip() for p in options.split("|") if p.strip()]
        if len(parts) < 2:
            parts = [p.strip() for p in options.split() if p.strip()]
        if not parts:
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, give options like `owo choose pizza | burger`")
            return
        await ctx.send(f"**🤔 | {ctx.author.display_name}**, I choose **{random.choice(parts)}**!")

    @commands.command(name="say")
    async def say(self, ctx: commands.Context, *, message: str) -> None:
        await ctx.send(discord.utils.escape_mentions(message)[:1900])

    @commands.command(name="roll")
    async def roll(self, ctx: commands.Context, sides: int = 6) -> None:
        s = max(2, min(1000, int(sides)))
        await ctx.send(f"🎲 **| {ctx.author.display_name}** rolled **{random.randint(1, s)}** (1–{s})!")

    @commands.command(name="ping")
    async def ping(self, ctx: commands.Context) -> None:
        await ctx.send(f"🏓 **|** Pong! **{round(self.bot.latency * 1000)}ms**")

    @commands.command(name="stats", aliases=["stat", "info"])
    async def stats(self, ctx: commands.Context) -> None:
        st = await self.bot.db.get_bot_stats()
        gid = ctx.guild.id if ctx.guild else 0
        disabled = []
        if ctx.guild:
            gs = await self.bot.db.get_guild_settings(ctx.guild.id)
            disabled = gs.get("disabled", [])
        disabled_txt = ", ".join(disabled) if disabled else "no disabled commands"

        embed = discord.Embed(
            description="Here's a little bit of information! If you need help with commands, type `owo help`.",
            color=config.DEFAULT_COLOR,
        )
        icon_url = self.bot.user.display_avatar.url if self.bot.user else None
        embed.set_author(name="OwO Bot Information", url=config.INVITE_URL, icon_url=icon_url)
        embed.add_field(
            name="Current Guild",
            value=(
                f"```md\n<userID:    {ctx.author.id}>\n"
                f"<channelID: {ctx.channel.id}>\n"
                f"<guildID:   {gid}>\n"
                f"<disabled:  {disabled_txt}>```"
            ),
            inline=False,
        )
        embed.add_field(
            name="Global information",
            value=(
                f"```md\n<Servers:       {len(self.bot.guilds):,}>\n"
                f"<OwOUsers:      {fmt_num(st['users'])}>\n"
                f"<animalsCaught: {fmt_num(st['total_animals'])}>\n"
                f"<TotalCowoncy:  {fmt_num(st['total_cowoncy'])}>\n"
                f"<SyncedEmojis:  {fmt_num(st['synced_emojis'])}>\n"
                f"<OwnerID:       {config.OWNER_ID}>```"
            ),
            inline=False,
        )
        await ctx.send(embed=embed)

    # ===== Meme Generation (ALL 11 commands from Screenshots 3 & 4) =====
    @commands.command(name="drake")
    async def drake(self, ctx: commands.Context, *, text: str) -> None:
        if not (config.MEMES_DIR / "drake.jpg").exists():
            await ctx.send("Meme template missing!")
            return
        parts = [p.strip() for p in text.split("|")]
        buf = _render_meme("drake.jpg", parts[0] if parts else "No", parts[1] if len(parts) > 1 else "Yes")
        await ctx.send(file=discord.File(buf, filename="drake.png"))

    @commands.command(name="tradeoffer")
    async def tradeoffer(self, ctx: commands.Context, *, text: str = "Tons of animals | Tons of captchas") -> None:
        if not (config.MEMES_DIR / "tradeoffer.jpg").exists():
            await ctx.send("Meme template missing!")
            return
        parts = [p.strip() for p in text.split("|")]
        left = parts[0] if parts else "I receive"
        right = parts[1] if len(parts) > 1 else "You receive"
        buf = _render_meme("tradeoffer.jpg", left, right)
        await ctx.send(file=discord.File(buf, filename="tradeoffer.png"))

    @commands.command(name="meme")
    async def meme(self, ctx: commands.Context, template: str = "tradeoffer", *, text: str = "OwO Bot | Your friendship") -> None:
        mapping = {
            "drake": "drake.jpg",
            "distracted": "distracted.jpg",
            "isthisa": "isthisa.jpg",
            "slapcar": "slap_car.jpg",
            "spongebob": "spongebob_chicken.jpg",
            "tradeoffer": "tradeoffer.jpg",
            "communism": "communism.png",
        }
        fname = mapping.get(template.lower())
        if not fname or not (config.MEMES_DIR / fname).exists():
            await ctx.send(f"Available templates: `{', '.join(mapping.keys())}`")
            return
        parts = [p.strip() for p in text.split("|")]
        buf = _render_meme(fname, parts[0], parts[1] if len(parts) > 1 else "")
        await ctx.send(file=discord.File(buf, filename=f"{template}.png"))

    @commands.command(name="isthisa")
    async def isthisa(self, ctx: commands.Context, *, text: str = "a butterfly?") -> None:
        if not (config.MEMES_DIR / "isthisa.jpg").exists():
            await ctx.send("Meme template missing!")
            return
        buf = _render_meme("isthisa.jpg", "Is this...", text)
        await ctx.send(file=discord.File(buf, filename="isthisa.png"))

    @commands.command(name="spongebobchicken", aliases=["mock", "chicken"])
    async def spongebobchicken(self, ctx: commands.Context, *, text: str = "OwO Bot") -> None:
        mocked = "".join(ch.upper() if i % 2 else ch.lower() for i, ch in enumerate(text))
        if (config.MEMES_DIR / "spongebob_chicken.jpg").exists():
            buf = _render_meme("spongebob_chicken.jpg", mocked)
            await ctx.send(content=mocked, file=discord.File(buf, filename="spongebob.png"))
        else:
            await ctx.send(mocked)

    @commands.command(name="slapcar")
    async def slapcar(self, ctx: commands.Context, *, text: str = "This bad boy | fits so many OwOs") -> None:
        parts = [p.strip() for p in text.split("|")]
        buf = _render_meme("slap_car.jpg", parts[0], parts[1] if len(parts) > 1 else "")
        await ctx.send(file=discord.File(buf, filename="slapcar.png"))

    @commands.command(name="distractedbf")
    async def distractedbf(self, ctx: commands.Context, *, text: str = "New Bot | OwO Bot") -> None:
        parts = [p.strip() for p in text.split("|")]
        buf = _render_meme("distracted.jpg", parts[0], parts[1] if len(parts) > 1 else "")
        await ctx.send(file=discord.File(buf, filename="distractedbf.png"))

    @commands.command(name="eject")
    async def eject(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        target = (member or ctx.author).display_name
        impostor = random.choice(["was An Impostor.", "was NOT An Impostor."])
        await ctx.send(f"🚀 **|** . 　　　。　　　　•\n　　　**{target}** {impostor}\n　　　　　`1 Impostor remains.`")

    @commands.command(name="emergencymeeting", aliases=["emergency"])
    async def emergencymeeting(self, ctx: commands.Context) -> None:
        await ctx.send(
            f"🚀 **| {ctx.author.display_name}** called an emergency meeting!\n"
            f"```[ EMERGENCY MEETING ] — Who is acting sus?```"
        )

    @commands.command(name="communismcat", aliases=["communism"])
    async def communismcat(self, ctx: commands.Context, *, text: str = "OUR cowoncy") -> None:
        if (config.MEMES_DIR / "communism.png").exists():
            buf = _render_meme("communism.png", text)
            await ctx.send(file=discord.File(buf, filename="communism.png"))
        else:
            await ctx.send(f"🛠️ **|** {text}")

    @commands.command(name="headpat")
    async def headpat(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        target = member or ctx.author
        gif_url = "https://cdn.otakugifs.xyz/gifs/pat/24d4f1f0b1815a56.gif"
        social = self.bot.get_cog("Social")
        if social and hasattr(social, "_get_gif_url"):
            gif_url = await social._get_gif_url("pat")
        embed = discord.Embed(color=config.DEFAULT_COLOR)
        embed.set_author(name=f"{ctx.author.display_name} headpats {target.display_name}!", icon_url=ctx.author.display_avatar.url)
        embed.set_image(url=gif_url)
        await ctx.send(embed=embed)

    @commands.command(name="waddle")
    async def waddle(self, ctx: commands.Context, member: discord.Member | None = None) -> None:
        target = member or ctx.author
        embed = discord.Embed(
            description=f"🐧 **{target.display_name}** is waddling happily! *waddle waddle~*",
            color=config.DEFAULT_COLOR,
        )
        embed.set_thumbnail(url=target.display_avatar.url)
        await ctx.send(embed=embed)

    # ===== Fun & Lookup =====
    @commands.command(name="define", aliases=["def"])
    async def define(self, ctx: commands.Context, *, word: str) -> None:
        clean = word.strip()
        await ctx.send(f"📖 **| Define:** `{clean}`\n> Look up full definition at https://en.wiktionary.org/wiki/{clean.replace(' ', '_')}")

    @commands.command(name="gif", aliases=["img"])
    async def gif(self, ctx: commands.Context, *, query: str = "owo") -> None:
        social = self.bot.get_cog("Social")
        q = query.lower().strip()
        if social and hasattr(social, "action_media") and q in social.action_media:
            url = await social._get_gif_url(q)
            embed = discord.Embed(color=config.DEFAULT_COLOR)
            embed.set_author(name=q, url=url, icon_url=ctx.author.display_avatar.url)
            embed.set_image(url=url)
            await ctx.send(embed=embed)
            return
        await ctx.send(f"🎞️ **| GIF Search:** `{query}`\n> https://tenor.com/search/{q.replace(' ', '-')}-gifs")

    @commands.command(name="pic")
    async def pic(self, ctx: commands.Context, *, query: str = "hug") -> None:
        await self.gif(ctx, query=query)

    @commands.command(name="translate", aliases=["listlang"])
    async def translate(self, ctx: commands.Context, lang: str = "owo", *, text: str = "") -> None:
        if not text:
            await ctx.send("🌐 **| Translate:** Use `owo translate owo <text>` or `owo translate listlang`!")
            return
        if lang.lower() == "owo":
            await ctx.send(f"🌐 **| (owo):** {owoify(text)[:1800]}")
        else:
            await ctx.send(f"🌐 **| ({lang}):** {text[:1800]}")

    @commands.command(name="bell", aliases=["strengthtest"])
    async def bell(self, ctx: commands.Context) -> None:
        score = 100 if (ctx.author.id == config.OWNER_ID) else random.randint(1, 100)
        msg = "🔔 **DING!! MAX POWER!**" if score >= 90 else ("💪 Solid swing!" if score >= 50 else "😅 Weak swing!")
        await ctx.send(f"🔨 **| {ctx.author.display_name}** swung the hammer and hit **{score}/100** — {msg}")

    # ===== EXACT Screenshots 3 & 4 `owo help` + per-command `owo help {command}` =====
    @commands.command(name="help", aliases=["commands", "cmds"])
    async def help_cmd(self, ctx: commands.Context, command_name: str | None = None) -> None:
        if command_name:
            key = command_name.lower().strip()
            social = self.bot.get_cog("Social")
            if key in COMMAND_HELP:
                syntax, desc, aliases, example = COMMAND_HELP[key]
                embed = discord.Embed(title=f"Command: {key}", description=desc, color=config.DEFAULT_COLOR)
                embed.add_field(name="Usage", value=f"`{syntax}`", inline=False)
                embed.add_field(name="Aliases", value=aliases, inline=True)
                embed.add_field(name="Example", value=f"`{example}`", inline=True)
                embed.set_footer(text="Need more help? Join discord.gg/owobot")
                await ctx.send(embed=embed)
                return
            if social and (key in social.s_emotes or key in social.u_emotes or key == "bully"):
                is_user = key in social.u_emotes or key == "bully"
                embed = discord.Embed(
                    title=f"Command: {key}",
                    description="Express your emotions on others!" if is_user else "Express your emotions!",
                    color=config.DEFAULT_COLOR,
                )
                embed.add_field(name="Usage", value=f"`owo {key} @user`" if is_user else f"`owo {key}`", inline=False)
                await ctx.send(embed=embed)
                return
            await ctx.send(f"**🚫 | {ctx.author.display_name}**, I couldn't find command `{command_name}`! Type `owo help`.")
            return

        embed = discord.Embed(
            description=(
                "Here is the list of commands!\n"
                "For more info on a specific command, use `owo help {command}`\n"
                f"Need more help? Come join our [guild]({config.SUPPORT_GUILD_URL})"
            ),
            color=config.DEFAULT_COLOR,
        )
        embed.set_author(name="Command List", icon_url=ctx.author.display_avatar.url)
        embed.add_field(name="🎖 Rankings", value="`top`  `my`", inline=False)
        embed.add_field(
            name="💰 Economy",
            value="`cowoncy`  `give`  `daily`  `vote`  `quest`  `checklist`  `shop`  `buy`",
            inline=False,
        )
        embed.add_field(
            name="🌱 Animals",
            value="`zoo`  `hunt`  `sell`  `sacrifice`  `battle`  `inv`  `equip`  `autohunt`  `owodex`  `lootbox`  `crate`  `team`  `weapon`  `rename`  `dismantle`  `boss`",
            inline=False,
        )
        embed.add_field(
            name="🎲 Gambling",
            value="`slots`  `coinflip`  `lottery`  `blackjack`  `snailgarden`  `mines`  `highlow`",
            inline=False,
        )
        embed.add_field(
            name="🎱 Fun",
            value="`8b`  `define`  `gif`  `pic`  `translate`  `roll`  `choose`  `bell`",
            inline=False,
        )
        embed.add_field(
            name="🎭 Social",
            value="`cookie`  `ship`  `pray`  `curse`  `marry`  `emoji`  `profile`  `level`  `wallpaper`  `owoify`  `avatar`",
            inline=False,
        )
        embed.add_field(
            name="😂 Meme Generation",
            value="`spongebobchicken`  `slapcar`  `isthisa`  `drake`  `distractedbf`  `communismcat`  `eject`  `emergencymeeting`  `headpat`  `tradeoffer`  `waddle`",
            inline=False,
        )
        embed.add_field(
            name="🙂 Emotes",
            value="`blush`  `cry`  `dance`  `lewd`  `pout`  `shrug`  `sleepy`  `smile`  `smug`  `thumbsup`  `wag`  `thinking`  `triggered`  `teehee`  `deredere`  `thonking`  `scoff`  `happy`  `thumbs`  `grin`",
            inline=False,
        )
        embed.add_field(
            name="🤗 Actions",
            value="`cuddle`  `hug`  `kiss`  `lick`  `nom`  `pat`  `poke`  `slap`  `stare`  `highfive`  `bite`  `greet`  `punch`  `handholding`  `tickle`  `kill`  `hold`  `pats`  `wave`  `boop`  `snuggle`  `bully`",
            inline=False,
        )
        embed.add_field(
            name="🔧 Utility",
            value="`ping`  `stats`  `link`  `guildlink`  `disable`  `censor`  `patreon`  `announcement`  `rules`  `suggest`  `shards`  `math`  `color`  `prefix`",
            inline=False,
        )
        await ctx.send(embed=embed)


async def setup(bot) -> None:
    await bot.add_cog(FunMemes(bot))
