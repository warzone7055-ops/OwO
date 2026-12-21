"""Official OwO Bot ranks, animals, gems, rings, prices, weapons, and gamble tables."""

# Exact official ranks, drop weights, sell cowoncy, sacrifice essence, XP
RANKS = [
    {"key": "common", "name": "Common", "emoji": "common", "weight": 58.8489, "price": 1, "essence": 1, "xp": 1, "tier": 1},
    {"key": "uncommon", "name": "Uncommon", "emoji": "uncommon", "weight": 30.0, "price": 3, "essence": 5, "xp": 10, "tier": 2},
    {"key": "rare", "name": "Rare", "emoji": "rare", "weight": 10.0, "price": 10, "essence": 20, "xp": 20, "tier": 3},
    {"key": "epic", "name": "Epic", "emoji": "epic", "weight": 1.0, "price": 250, "essence": 250, "xp": 400, "tier": 4},
    {"key": "mythic", "name": "Mythical", "emoji": "mythic", "weight": 0.1, "price": 5000, "essence": 3000, "xp": 1000, "tier": 5},
    {"key": "legendary", "name": "Legendary", "emoji": "legendary", "weight": 0.05, "price": 15000, "essence": 10000, "xp": 2000, "tier": 6},
    {"key": "gem", "name": "Gem", "emoji": "gem", "weight": 0.01, "price": 30000, "essence": 20000, "xp": 5000, "tier": 7},
    {"key": "fabled", "name": "Fabled", "emoji": "fabled", "weight": 0.001, "price": 250000, "essence": 100000, "xp": 100000, "tier": 8},
    {"key": "distorted", "name": "Distorted", "emoji": "distorted", "weight": 0.00025, "price": 300000, "essence": 200000, "xp": 100000, "tier": 9},
    {"key": "hidden", "name": "Hidden", "emoji": "hidden", "weight": 0.0001, "price": 1000000, "essence": 500000, "xp": 300000, "tier": 10},
]

RANK_MAP = {r["key"]: r for r in RANKS}

# Authentic OwO Bot animal pools per rank
ANIMALS = {
    "common": [("bee", "🐝"), ("bug", "🐛"), ("snail", "🐌"), ("beetle", "🐞"), ("butterfly", "🦋")],
    "uncommon": [("chick", "🐥"), ("mouse", "🐭"), ("chicken", "🐔"), ("rabbit", "🐰"), ("chipmunk", "🐿️")],
    "rare": [("sheep", "🐑"), ("pig", "🐷"), ("cow", "🐮"), ("dog", "🐶"), ("cat", "🐱")],
    "epic": [("crocodile", "🐊"), ("tiger", "🐯"), ("penguin", "🐧"), ("elephant", "🐘"), ("whale", "🐳")],
    "mythic": [("dragon", "🐉"), ("unicorn", "🦄"), ("snowman", "☃️"), ("ghost", "👻"), ("dinosaur", "🦕")],
    "legendary": [("deer", "🦌"), ("fox", "🦊"), ("lion", "🦁"), ("owl", "🦉"), ("squid", "🦑")],
    "gem": [("gcamel", "🐪"), ("gfish", "🐟"), ("gshrimp", "🦐"), ("gspider", "🕷️"), ("gpanda", "🐼")],
    "fabled": [("fboar", "🐗"), ("feagle", "🦅"), ("ffrog", "🐸"), ("fgorilla", "🦍"), ("fwolf", "🐺")],
    "distorted": [("dglitch", "👾"), ("dpixel", "🌀"), ("dvoid", "🌌")],
    "hidden": [("hshadow", "🌑"), ("hstar", "✨"), ("hpenguin", "👑")],
}

ANIMAL_META = {}
for rkey, alist in ANIMALS.items():
    for akey, aicon in alist:
        ANIMAL_META[akey] = {"key": akey, "icon": aicon, "rank": rkey, "name": akey.capitalize()}

# Exact official rings.json prices (IDs 1–7)
RINGS = {
    "1": {"id": "1", "name": "Common Ring", "emoji": "cring", "price": 10},
    "2": {"id": "2", "name": "Uncommon Ring", "emoji": "uring", "price": 100},
    "3": {"id": "3", "name": "Rare Ring", "emoji": "rring", "price": 1000},
    "4": {"id": "4", "name": "Epic Ring", "emoji": "ering", "price": 10000},
    "5": {"id": "5", "name": "Mythical Ring", "emoji": "mring", "price": 100000},
    "6": {"id": "6", "name": "Legendary Ring", "emoji": "lring", "price": 1000000},
    "7": {"id": "7", "name": "Fabled Ring", "emoji": "fring", "price": 10000000},
}

# Official Lootbox / Crate / Gem items (matching exact IDs from official OwO Bot)
ITEMS = {
    "050": {"id": "050", "name": "Lootbox", "emoji": "box", "kind": "box", "price": 0},
    "100": {"id": "100", "name": "Weapon Crate", "emoji": "crate", "kind": "crate", "price": 0},
    # Hunting Gems (051-057) -> extra animals per hunt
    "051": {"id": "051", "name": "Common Hunting Gem", "emoji": "cgem1", "kind": "gem", "slot": "hunt", "bonus": 1, "uses": 25, "weight": 22},
    "052": {"id": "052", "name": "Uncommon Hunting Gem", "emoji": "ugem1", "kind": "gem", "slot": "hunt", "bonus": 3, "uses": 25, "weight": 22},
    "053": {"id": "053", "name": "Rare Hunting Gem", "emoji": "rgem1", "kind": "gem", "slot": "hunt", "bonus": 4, "uses": 25, "weight": 20},
    "054": {"id": "054", "name": "Epic Hunting Gem", "emoji": "egem1", "kind": "gem", "slot": "hunt", "bonus": 6, "uses": 25, "weight": 20},
    "055": {"id": "055", "name": "Mythical Hunting Gem", "emoji": "mgem1", "kind": "gem", "slot": "hunt", "bonus": 8, "uses": 25, "weight": 10},
    "056": {"id": "056", "name": "Legendary Hunting Gem", "emoji": "lgem1", "kind": "gem", "slot": "hunt", "bonus": 10, "uses": 25, "weight": 5},
    "057": {"id": "057", "name": "Fabled Hunting Gem", "emoji": "fgem1", "kind": "gem", "slot": "hunt", "bonus": 12, "uses": 25, "weight": 1},
    # Empowering Gems (065-071) -> double animals
    "065": {"id": "065", "name": "Common Empowering Gem", "emoji": "cgem3", "kind": "gem", "slot": "emp", "mult": 2, "uses": 50, "weight": 22},
    "066": {"id": "066", "name": "Uncommon Empowering Gem", "emoji": "ugem3", "kind": "gem", "slot": "emp", "mult": 2, "uses": 100, "weight": 22},
    "067": {"id": "067", "name": "Rare Empowering Gem", "emoji": "rgem3", "kind": "gem", "slot": "emp", "mult": 2, "uses": 250, "weight": 20},
    "068": {"id": "068", "name": "Epic Empowering Gem", "emoji": "egem3", "kind": "gem", "slot": "emp", "mult": 2, "uses": 450, "weight": 20},
    "069": {"id": "069", "name": "Mythical Empowering Gem", "emoji": "mgem3", "kind": "gem", "slot": "emp", "mult": 2, "uses": 525, "weight": 10},
    "070": {"id": "070", "name": "Legendary Empowering Gem", "emoji": "lgem3", "kind": "gem", "slot": "emp", "mult": 2, "uses": 800, "weight": 5},
    "071": {"id": "071", "name": "Fabled Empowering Gem", "emoji": "fgem3", "kind": "gem", "slot": "emp", "mult": 2, "uses": 1000, "weight": 1},
    # Lucky Gems (072-078) -> luck boost & +animals
    "072": {"id": "072", "name": "Common Lucky Gem", "emoji": "cgem4", "kind": "gem", "slot": "lucky", "bonus": 1, "uses": 50, "weight": 22},
    "073": {"id": "073", "name": "Uncommon Lucky Gem", "emoji": "ugem4", "kind": "gem", "slot": "lucky", "bonus": 2, "uses": 100, "weight": 22},
    "074": {"id": "074", "name": "Rare Lucky Gem", "emoji": "rgem4", "kind": "gem", "slot": "lucky", "bonus": 3, "uses": 250, "weight": 20},
    "075": {"id": "075", "name": "Epic Lucky Gem", "emoji": "egem4", "kind": "gem", "slot": "lucky", "bonus": 4, "uses": 450, "weight": 20},
    "076": {"id": "076", "name": "Mythical Lucky Gem", "emoji": "mgem4", "kind": "gem", "slot": "lucky", "bonus": 5, "uses": 525, "weight": 10},
    "077": {"id": "077", "name": "Legendary Lucky Gem", "emoji": "lgem4", "kind": "gem", "slot": "lucky", "bonus": 6, "uses": 800, "weight": 5},
    "078": {"id": "078", "name": "Fabled Lucky Gem", "emoji": "fgem4", "kind": "gem", "slot": "lucky", "bonus": 7, "uses": 1000, "weight": 1},
    # Special Gems (079-085)
    "085": {"id": "085", "name": "Fabled Special Gem", "emoji": "fstar", "kind": "gem", "slot": "special", "bonus": 3, "uses": 1000, "weight": 1},
}

# Slot symbols & payouts matching official slots.js
SLOT_SYMBOLS = [
    {"key": "eggplant", "emoji": "eggplant", "mult": 1, "weight": 32},
    {"key": "heart", "emoji": "heart", "mult": 2, "weight": 28},
    {"key": "cherry", "emoji": "cherry", "mult": 3, "weight": 20},
    {"key": "cowoncy", "emoji": "cowoncy", "mult": 4, "weight": 14},
    {"key": "owo", "emoji": "o_", "mult": 10, "weight": 6},
]

# Weapon pool for crates
WEAPONS = [
    ("Great Sword", "Common", 15),
    ("Healing Staff", "Uncommon", 24),
    ("Flame Wand", "Rare", 38),
    ("Orb of Potency", "Epic", 56),
    ("Defender's Aegis", "Mythical", 78),
    ("Rune Blade", "Legendary", 110),
    ("Fabled Dagger", "Fabled", 160),
]

EIGHT_BALL_REPLIES = [
    "It is certain.",
    "Without a doubt.",
    "Yes – definitely!",
    "Signs point to yes.",
    "Most likely.",
    "Ask again later.",
    "Better not tell you now.",
    "Don't count on it.",
    "My sources say no.",
    "Very doubtful.",
    "OwO says YES!",
]

SOCIAL_GIFS = {
    "hug": ["hugs you tightly!", "gives you a warm bear hug!"],
    "kiss": ["gives you a sweet kiss!", "kisses your cheek!"],
    "pat": ["pats your head gently!", "gives you comforting headpats!"],
    "slap": ["slaps you playfully!", "gives a dramatic slap!"],
    "cuddle": ["cuddles up next to you!", "wraps you in cozy cuddles!"],
    "boop": ["boops your nose!", "boop!"],
    "blush": ["blushes bright red!", "hides their blushing face!"],
    "cry": ["starts crying dramatic tears!", "sniffs and cries!"],
    "dance": ["dances happily!", "breaks out into an OwO dance!"],
    "lick": ["licks you!", "mlem!"],
    "poke": ["pokes your shoulder!", "poke poke!"],
}

QUEST_TEMPLATES = [
    "Hunt 10 animals using `owo hunt` — Reward: **1,500** cowoncy + **1** lootbox",
    "Battle 5 times using `owo battle` — Reward: **2,000** cowoncy + **1** weapon crate",
    "Send a cookie to a friend with `owo cookie @user` — Reward: **1,000** cowoncy",
    "Gamble 3 times on `owo slots` or `owo cf` — Reward: **1,200** cowoncy",
    "Say `owo pray` to boost your luck — Reward: **800** cowoncy",
]
