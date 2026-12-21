# OwO Discord Bot (Python + SQLite + Auto Emoji Sync)

Aapka complete **OwO Bot** clone — **Python (`discord.py` 2.5+)** + **SQLite (`owo_bot.db`)** + **Auto Emoji Upload** + **Owner Unlimited Cowoncy & 100% Luck** + **Bot Logo & Banner**.

## Key Features
- **Bot Name:** `OwO` (Logo: `assets/logo.png` 512×512, Banner: `assets/banner.png` 1024×400)
- **Owner ID:** `1551543508991611075` (configured in `.env`)
  - `owo give @user <amount>` — Owner kisi ko bhi **unlimited cowoncy** send kar sakta hai (zero deduction!)
  - **100% Luck** — Owner ko `slots` (o w o 10x jackpot), `coinflip`, `dice`, `blackjack`, `hunt` (Legendary/Gem/Fabled/Distorted/Hidden), `lootbox`, `crate`, aur `pray` par 100% luck milta hai!
  - Owner commands: `owo addcash`, `owo setcash`, `owo setluck`, `owo givebox`, `owo givecrate`, `owo givegem`, `owo syncemojis all`
- **Auto Emoji Sync:** Bot start hote hi `emojis.json` se official OwO Bot emojis download karke aapke bot ke **Application Emojis** (up to 2,000 emojis — kisi boosted server ki zarurat nahi!) me automatically upload karta hai aur live `<:name:id>` / `<a:name:id>` tags `owo_bot.db` me save karke har reply me use karta hai.
- **SQLite Database (`owo_bot.db`):** Pre-initialized schema ke saath ready hai — users, balances, zoo animals, inventory, active gems, cooldowns, checklists, marriages, lottery, aur synced emoji tags sab local file me store hota hai.
- **All Core Commands Included:** Economy (`cash`, `daily`, `give`, `checklist`, `claim`, `quest`, `shop`, `buy`, `inv`, `sell`, `sac`, `top`, `profile`), Animals (`hunt`, `autohunt`, `zoo`, `owodex`, `lootbox`, `crate`, `use`, `battle`, `team`), Gambling (`slots`, `coinflip`, `dice`, `blackjack`, `lottery`), Social (`hug`, `kiss`, `pat`, `slap`, `cuddle`, `boop`, `blush`, `cry`, `dance`, `lick`, `poke`, `cookie`, `pray`, `curse`, `ship`, `marry`, `divorce`), Fun & Memes (`owoify`, `8ball`, `choose`, `say`, `roll`, `drake`, `meme`, `stats`, `ping`, `help`).

## Setup Guide (PC / VPS / Android Termux)

1. **Discord Developer Portal** par jao: https://discord.com/developers/applications
   - New Application banao → Name: `OwO`
   - **Bot** tab → `MESSAGE CONTENT INTENT` aur `SERVER MEMBERS INTENT` **ON** karo
   - **Reset Token** karke apna bot token copy karo
   - **Bot Icon & Banner** me `assets/logo.png` aur `assets/banner.png` upload kar do
   - **OAuth2 → URL Generator** → `bot` select karo → Permissions: `Send Messages`, `Embed Links`, `Attach Files`, `Use External Emojis`, `Read Message History` → invite link se apne server me add karo

2. **Install & Run:**
   ```bash
   cp .env.example .env
   # .env file khol kar DISCORD_TOKEN= apna token paste karo
   pip install -r requirements.txt
   python bot.py
   ```
   *(Linux/Termux: `bash start.sh`, Windows: `start.bat`)*

3. **Full Emoji Sync (optional):**
   Startup par pehle `120` official core/rank/gem/ring/gamble emojis auto-upload hote hain. Baaki sab (up to 1,349) upload karne ke liye Discord me chalao:
   ```
   owo syncemojis all
   ```
