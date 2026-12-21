"""Configuration for the OwO Discord Bot clone (matching official ChristopherBThai/Discord-OwO-Bot)."""
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

BOT_NAME = os.getenv("BOT_NAME", "OwO").strip() or "OwO"
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "").strip()

# Official OwO Bot (408785106942164992) bio & streaming status
BOT_BIO = os.getenv("BOT_BIO", "OwO What's this? Type 'owo help' for a list of commands!")
BOT_STATUS_TEXT = os.getenv("BOT_STATUS_TEXT", " with {guilds} servers!")
BOT_STATUS_URL = os.getenv("BOT_STATUS_URL", "https://www.twitch.tv/owobotplays")

# Owner has unlimited owo give + 100% luck across hunt, slots, coinflip, lootbox, crate, pray, dice, blackjack, highlow, mines, snailgarden
OWNER_ID = int(os.getenv("OWNER_ID", "1551543508991611075"))

# Default OwO prefixes (case-insensitive matching handled in bot.py)
PREFIXES = [p.strip().lower() for p in os.getenv("PREFIXES", "owo,o").split(",") if p.strip()]

# SQLite database file
DB_PATH = str(BASE_DIR / os.getenv("DB_PATH", "owo_bot.db"))

# Auto-sync official OwO Bot emojis from emojis.json on startup
# Uses Discord Application Emojis API (up to 2,000 emojis, no server boost needed!)
# Optionally set EMOJI_GUILD_ID to upload to a specific server instead.
AUTO_SYNC_EMOJIS = os.getenv("AUTO_SYNC_EMOJIS", "true").lower() in ("1", "true", "yes", "on")
SYNC_EMOJI_LIMIT = int(os.getenv("SYNC_EMOJI_LIMIT", "120"))
EMOJI_GUILD_ID = int(os.getenv("EMOJI_GUILD_ID", "0") or 0)

ASSETS_DIR = BASE_DIR / "assets"
MEMES_DIR = ASSETS_DIR / "memes"
EMOJIS_CORE_PATH = BASE_DIR / "emojis.json"
EMOJIS_FULL_PATH = BASE_DIR / "emojis_full.json"
EMOTES_DATA_PATH = BASE_DIR / "emotes_data.json"
ACTION_MEDIA_PATH = BASE_DIR / "action_media.json"

# Official OwO Bot metadata & links
OFFICIAL_APP_ID = "408785106942164992"
SUPPORT_GUILD_URL = os.getenv("SUPPORT_GUILD_URL", "https://discord.gg/owobot")
INVITE_URL = os.getenv(
    "INVITE_URL",
    "https://discord.com/api/oauth2/authorize?client_id=408785106942164992&permissions=444480&scope=bot",
)
PATREON_URL = os.getenv("PATREON_URL", "https://www.patreon.com/owobot")
PRIVACY_URL = "https://owobot.com/privacy-policy"
TOS_URL = "https://owobot.com/terms-of-service"
LATEST_ANNOUNCEMENT = os.getenv(
    "LATEST_ANNOUNCEMENT",
    "OwO Master Copy is online! Use `owo top` for the interactive global leaderboard, `owo help {command}` for command info, and `owo boss` for raid battles!",
)

# Exact official embed colors from Discord-OwO-Bot src/data/config.json
DEFAULT_COLOR = 0x7DBCEB   # 8240363
SUCCESS_COLOR = 0x00FF00   # 65280
FAIL_COLOR = 0xFF0000      # 16711680
TIMEOUT_COLOR = 0x616163   # 6381923
ACCENT_CYAN = 0x7DBCEB
