"""SQLite database layer (owo_bot.db) for OwO Discord Bot clone."""
from __future__ import annotations

import json
import sqlite3
import time
from typing import Any, Dict, List, Optional, Tuple

SCHEMA_SQL = """
PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT DEFAULT '',
    cowoncy INTEGER NOT NULL DEFAULT 500,
    xp INTEGER NOT NULL DEFAULT 0,
    level INTEGER NOT NULL DEFAULT 1,
    daily_streak INTEGER NOT NULL DEFAULT 0,
    last_daily INTEGER NOT NULL DEFAULT 0,
    pray_points INTEGER NOT NULL DEFAULT 0,
    luck_override INTEGER DEFAULT NULL,
    cookies INTEGER NOT NULL DEFAULT 0,
    lootboxes INTEGER NOT NULL DEFAULT 0,
    weapon_crates INTEGER NOT NULL DEFAULT 0,
    essence INTEGER NOT NULL DEFAULT 0,
    huntbot_essence INTEGER NOT NULL DEFAULT 0,
    weapon_shards INTEGER NOT NULL DEFAULT 0,
    total_hunts INTEGER NOT NULL DEFAULT 0,
    total_battles INTEGER NOT NULL DEFAULT 0,
    total_wins INTEGER NOT NULL DEFAULT 0,
    partner_id INTEGER DEFAULT NULL,
    married_ring_id INTEGER DEFAULT NULL,
    married_at INTEGER DEFAULT NULL,
    bio TEXT NOT NULL DEFAULT 'No bio set yet.',
    created_at INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS suggestions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    guild_id INTEGER DEFAULT NULL,
    message TEXT NOT NULL,
    created_at INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS rules_agreements (
    user_id INTEGER PRIMARY KEY,
    agreed INTEGER NOT NULL DEFAULT 1,
    updated_at INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS zoo (
    user_id INTEGER NOT NULL,
    animal_key TEXT NOT NULL,
    rank_key TEXT NOT NULL,
    count INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (user_id, animal_key)
);

CREATE TABLE IF NOT EXISTS inventory (
    user_id INTEGER NOT NULL,
    item_id TEXT NOT NULL,
    count INTEGER NOT NULL DEFAULT 0,
    uses_left INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (user_id, item_id)
);

CREATE TABLE IF NOT EXISTS active_gems (
    user_id INTEGER NOT NULL,
    slot TEXT NOT NULL,
    item_id TEXT NOT NULL,
    uses_left INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (user_id, slot)
);

CREATE TABLE IF NOT EXISTS cooldowns (
    user_id INTEGER NOT NULL,
    command TEXT NOT NULL,
    ready_at REAL NOT NULL,
    PRIMARY KEY (user_id, command)
);

CREATE TABLE IF NOT EXISTS checklist (
    user_id INTEGER NOT NULL,
    day_key TEXT NOT NULL,
    tasks_json TEXT NOT NULL,
    PRIMARY KEY (user_id, day_key)
);

CREATE TABLE IF NOT EXISTS battle_team (
    user_id INTEGER NOT NULL,
    slot INTEGER NOT NULL,
    animal_key TEXT NOT NULL,
    PRIMARY KEY (user_id, slot)
);

CREATE TABLE IF NOT EXISTS lottery (
    user_id INTEGER PRIMARY KEY,
    amount INTEGER NOT NULL DEFAULT 0,
    updated_at INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS synced_emojis (
    name TEXT PRIMARY KEY,
    discord_id TEXT NOT NULL,
    animated INTEGER NOT NULL DEFAULT 0,
    tag TEXT NOT NULL,
    source_id TEXT DEFAULT '',
    synced_at INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS guild_settings (
    guild_id INTEGER PRIMARY KEY,
    prefix TEXT DEFAULT NULL,
    disabled_cmds_json TEXT NOT NULL DEFAULT '[]',
    censor_enabled INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS weapons (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    weapon_name TEXT NOT NULL,
    rarity TEXT NOT NULL,
    power INTEGER NOT NULL DEFAULT 15,
    level INTEGER NOT NULL DEFAULT 1,
    equipped_slot INTEGER DEFAULT NULL
);

CREATE TABLE IF NOT EXISTS pet_meta (
    user_id INTEGER NOT NULL,
    animal_key TEXT NOT NULL,
    nickname TEXT DEFAULT NULL,
    description TEXT DEFAULT NULL,
    PRIMARY KEY (user_id, animal_key)
);

CREATE TABLE IF NOT EXISTS pending_marriages (
    target_id INTEGER PRIMARY KEY,
    proposer_id INTEGER NOT NULL,
    ring_id TEXT NOT NULL,
    created_at INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS user_prefs (
    user_id INTEGER PRIMARY KEY,
    profile_color TEXT NOT NULL DEFAULT '#7dbceb',
    wallpaper TEXT NOT NULL DEFAULT 'Default'
);

CREATE INDEX IF NOT EXISTS idx_users_cowoncy ON users (cowoncy DESC);
CREATE INDEX IF NOT EXISTS idx_users_hb ON users (huntbot_essence DESC);
CREATE INDEX IF NOT EXISTS idx_zoo_user ON zoo (user_id);
CREATE INDEX IF NOT EXISTS idx_inventory_user ON inventory (user_id);
CREATE INDEX IF NOT EXISTS idx_weapons_user ON weapons (user_id);
"""


def init_sync_db(db_path: str) -> None:
    """Create the SQLite schema synchronously (used when bundling fresh owo_bot.db)."""
    conn = sqlite3.connect(db_path)
    try:
        conn.executescript(SCHEMA_SQL)
        # Ensure migration for older DBs lacking huntbot_essence
        cols = {r[1] for r in conn.execute("PRAGMA table_info(users)").fetchall()}
        if "huntbot_essence" not in cols:
            conn.execute("ALTER TABLE users ADD COLUMN huntbot_essence INTEGER NOT NULL DEFAULT 0")
        conn.commit()
    finally:
        conn.close()


class Database:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        self.conn: Optional[Any] = None

    async def connect(self) -> None:
        import aiosqlite

        self.conn = await aiosqlite.connect(self.db_path)
        self.conn.row_factory = aiosqlite.Row
        await self.conn.executescript(SCHEMA_SQL)
        cur = await self.conn.execute("PRAGMA table_info(users)")
        cols = {r[1] for r in await cur.fetchall()}
        if "huntbot_essence" not in cols:
            await self.conn.execute("ALTER TABLE users ADD COLUMN huntbot_essence INTEGER NOT NULL DEFAULT 0")
        await self.conn.commit()

    async def close(self) -> None:
        if self.conn:
            await self.conn.close()
            self.conn = None

    async def ensure_user(self, user_id: int, username: str = "") -> Dict[str, Any]:
        assert self.conn is not None
        now = int(time.time())
        await self.conn.execute(
            """
            INSERT INTO users (user_id, username, created_at)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET username = CASE WHEN excluded.username != '' THEN excluded.username ELSE users.username END
            """,
            (user_id, username, now),
        )
        await self.conn.commit()
        cur = await self.conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        row = await cur.fetchone()
        return dict(row)

    async def get_user(self, user_id: int) -> Dict[str, Any]:
        return await self.ensure_user(user_id)

    async def add_cowoncy(self, user_id: int, delta: int, username: str = "") -> int:
        assert self.conn is not None
        await self.ensure_user(user_id, username)
        await self.conn.execute(
            "UPDATE users SET cowoncy = MAX(0, cowoncy + ?) WHERE user_id = ?",
            (int(delta), user_id),
        )
        await self.conn.commit()
        cur = await self.conn.execute("SELECT cowoncy FROM users WHERE user_id = ?", (user_id,))
        row = await cur.fetchone()
        return int(row["cowoncy"])

    async def set_cowoncy(self, user_id: int, amount: int) -> int:
        assert self.conn is not None
        await self.ensure_user(user_id)
        safe = max(0, int(amount))
        await self.conn.execute("UPDATE users SET cowoncy = ? WHERE user_id = ?", (safe, user_id))
        await self.conn.commit()
        return safe

    async def add_xp(self, user_id: int, amount: int) -> Tuple[int, int, bool]:
        assert self.conn is not None
        user = await self.ensure_user(user_id)
        new_xp = int(user["xp"]) + max(0, int(amount))
        old_level = int(user["level"])
        new_level = max(1, int((new_xp / 100) ** 0.5) + 1)
        await self.conn.execute(
            "UPDATE users SET xp = ?, level = ? WHERE user_id = ?",
            (new_xp, new_level, user_id),
        )
        await self.conn.commit()
        return new_xp, new_level, new_level > old_level

    async def update_field(self, user_id: int, field: str, value: Any) -> None:
        allowed = {
            "daily_streak",
            "last_daily",
            "pray_points",
            "luck_override",
            "cookies",
            "lootboxes",
            "weapon_crates",
            "essence",
            "huntbot_essence",
            "weapon_shards",
            "total_hunts",
            "total_battles",
            "total_wins",
            "partner_id",
            "married_ring_id",
            "married_at",
            "bio",
        }
        if field not in allowed:
            raise ValueError(f"Disallowed field: {field}")
        assert self.conn is not None
        await self.ensure_user(user_id)
        await self.conn.execute(f"UPDATE users SET {field} = ? WHERE user_id = ?", (value, user_id))
        await self.conn.commit()

    async def increment_field(self, user_id: int, field: str, delta: int) -> int:
        allowed = {
            "pray_points",
            "cookies",
            "lootboxes",
            "weapon_crates",
            "essence",
            "huntbot_essence",
            "weapon_shards",
            "total_hunts",
            "total_battles",
            "total_wins",
        }
        if field not in allowed:
            raise ValueError(f"Disallowed field: {field}")
        assert self.conn is not None
        await self.ensure_user(user_id)
        await self.conn.execute(
            f"UPDATE users SET {field} = MAX(0, {field} + ?) WHERE user_id = ?",
            (int(delta), user_id),
        )
        await self.conn.commit()
        cur = await self.conn.execute(f"SELECT {field} FROM users WHERE user_id = ?", (user_id,))
        row = await cur.fetchone()
        return int(row[0])

    # Cooldowns
    async def check_cooldown(self, user_id: int, command: str) -> float:
        assert self.conn is not None
        cur = await self.conn.execute(
            "SELECT ready_at FROM cooldowns WHERE user_id = ? AND command = ?",
            (user_id, command),
        )
        row = await cur.fetchone()
        if not row:
            return 0.0
        remaining = float(row["ready_at"]) - time.time()
        return max(0.0, remaining)

    async def set_cooldown(self, user_id: int, command: str, seconds: float) -> None:
        assert self.conn is not None
        ready_at = time.time() + seconds
        await self.conn.execute(
            """
            INSERT INTO cooldowns (user_id, command, ready_at)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, command) DO UPDATE SET ready_at = excluded.ready_at
            """,
            (user_id, command, ready_at),
        )
        await self.conn.commit()

    # Zoo
    async def add_animal(self, user_id: int, animal_key: str, rank_key: str, count: int = 1) -> None:
        assert self.conn is not None
        await self.conn.execute(
            """
            INSERT INTO zoo (user_id, animal_key, rank_key, count)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id, animal_key) DO UPDATE SET count = zoo.count + excluded.count
            """,
            (user_id, animal_key, rank_key, int(count)),
        )
        await self.conn.commit()

    async def get_zoo(self, user_id: int) -> List[Dict[str, Any]]:
        assert self.conn is not None
        cur = await self.conn.execute(
            "SELECT animal_key, rank_key, count FROM zoo WHERE user_id = ? AND count > 0",
            (user_id,),
        )
        return [dict(r) for r in await cur.fetchall()]

    async def remove_animal(self, user_id: int, animal_key: str, count: int) -> int:
        assert self.conn is not None
        cur = await self.conn.execute(
            "SELECT count FROM zoo WHERE user_id = ? AND animal_key = ?",
            (user_id, animal_key),
        )
        row = await cur.fetchone()
        if not row:
            return 0
        removed = min(int(row["count"]), int(count))
        remaining = int(row["count"]) - removed
        if remaining <= 0:
            await self.conn.execute("DELETE FROM zoo WHERE user_id = ? AND animal_key = ?", (user_id, animal_key))
        else:
            await self.conn.execute(
                "UPDATE zoo SET count = ? WHERE user_id = ? AND animal_key = ?",
                (remaining, user_id, animal_key),
            )
        await self.conn.commit()
        return removed

    # Inventory
    async def add_item(self, user_id: int, item_id: str, count: int = 1) -> None:
        assert self.conn is not None
        await self.conn.execute(
            """
            INSERT INTO inventory (user_id, item_id, count)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, item_id) DO UPDATE SET count = inventory.count + excluded.count
            """,
            (user_id, str(item_id), int(count)),
        )
        await self.conn.commit()

    async def get_inventory(self, user_id: int) -> Dict[str, int]:
        assert self.conn is not None
        cur = await self.conn.execute(
            "SELECT item_id, count FROM inventory WHERE user_id = ? AND count > 0",
            (user_id,),
        )
        return {str(r["item_id"]): int(r["count"]) for r in await cur.fetchall()}

    async def remove_item(self, user_id: int, item_id: str, count: int = 1) -> bool:
        assert self.conn is not None
        cur = await self.conn.execute(
            "SELECT count FROM inventory WHERE user_id = ? AND item_id = ?",
            (user_id, str(item_id)),
        )
        row = await cur.fetchone()
        if not row or int(row["count"]) < count:
            return False
        remaining = int(row["count"]) - count
        if remaining <= 0:
            await self.conn.execute("DELETE FROM inventory WHERE user_id = ? AND item_id = ?", (user_id, str(item_id)))
        else:
            await self.conn.execute(
                "UPDATE inventory SET count = ? WHERE user_id = ? AND item_id = ?",
                (remaining, user_id, str(item_id)),
            )
        await self.conn.commit()
        return True

    # Active Gems
    async def set_active_gem(self, user_id: int, slot: str, item_id: str, uses_left: int) -> None:
        assert self.conn is not None
        await self.conn.execute(
            """
            INSERT INTO active_gems (user_id, slot, item_id, uses_left)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id, slot) DO UPDATE SET item_id = excluded.item_id, uses_left = excluded.uses_left
            """,
            (user_id, slot, str(item_id), int(uses_left)),
        )
        await self.conn.commit()

    async def get_active_gems(self, user_id: int) -> Dict[str, Dict[str, Any]]:
        assert self.conn is not None
        cur = await self.conn.execute(
            "SELECT slot, item_id, uses_left FROM active_gems WHERE user_id = ? AND uses_left > 0",
            (user_id,),
        )
        return {r["slot"]: {"item_id": r["item_id"], "uses_left": int(r["uses_left"])} for r in await cur.fetchall()}

    async def consume_active_gems(self, user_id: int) -> List[str]:
        assert self.conn is not None
        gems = await self.get_active_gems(user_id)
        broken: List[str] = []
        for slot, data in gems.items():
            new_uses = data["uses_left"] - 1
            if new_uses <= 0:
                await self.conn.execute("DELETE FROM active_gems WHERE user_id = ? AND slot = ?", (user_id, slot))
                broken.append(data["item_id"])
            else:
                await self.conn.execute(
                    "UPDATE active_gems SET uses_left = ? WHERE user_id = ? AND slot = ?",
                    (new_uses, user_id, slot),
                )
        await self.conn.commit()
        return broken

    # Checklist
    async def get_checklist(self, user_id: int, day_key: str) -> Dict[str, Any]:
        assert self.conn is not None
        cur = await self.conn.execute(
            "SELECT tasks_json FROM checklist WHERE user_id = ? AND day_key = ?",
            (user_id, day_key),
        )
        row = await cur.fetchone()
        if row:
            return json.loads(row["tasks_json"])
        tasks = {"daily": False, "vote": False, "cookie": False, "hunt": False, "battle": False}
        await self.conn.execute(
            "INSERT INTO checklist (user_id, day_key, tasks_json) VALUES (?, ?, ?)",
            (user_id, day_key, json.dumps(tasks)),
        )
        await self.conn.commit()
        return tasks

    async def mark_checklist(self, user_id: int, day_key: str, task: str) -> None:
        assert self.conn is not None
        tasks = await self.get_checklist(user_id, day_key)
        tasks[task] = True
        await self.conn.execute(
            "UPDATE checklist SET tasks_json = ? WHERE user_id = ? AND day_key = ?",
            (json.dumps(tasks), user_id, day_key),
        )
        await self.conn.commit()

    # Lottery
    async def add_lottery(self, user_id: int, amount: int) -> Tuple[int, int]:
        assert self.conn is not None
        now = int(time.time())
        await self.conn.execute(
            """
            INSERT INTO lottery (user_id, amount, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET amount = lottery.amount + excluded.amount, updated_at = excluded.updated_at
            """,
            (user_id, int(amount), now),
        )
        await self.conn.commit()
        cur = await self.conn.execute("SELECT amount FROM lottery WHERE user_id = ?", (user_id,))
        mine = int((await cur.fetchone())["amount"])
        cur2 = await self.conn.execute("SELECT COALESCE(SUM(amount), 0) AS total FROM lottery")
        total = int((await cur2.fetchone())["total"])
        return mine, total

    async def get_lottery_summary(self, user_id: int) -> Tuple[int, int, int]:
        assert self.conn is not None
        cur = await self.conn.execute("SELECT amount FROM lottery WHERE user_id = ?", (user_id,))
        row = await cur.fetchone()
        mine = int(row["amount"]) if row else 0
        cur2 = await self.conn.execute("SELECT COALESCE(SUM(amount), 0) AS total, COUNT(*) AS cnt FROM lottery")
        r2 = await cur2.fetchone()
        return mine, int(r2["total"]), int(r2["cnt"])

    # Leaderboards (with exact pagination + rank math matching OwO Bot)
    _LB_COLUMNS = {
        "huntbot_essence",
        "cowoncy",
        "total_hunts",
        "xp",
        "cookies",
        "pray_points",
        "weapon_shards",
        "total_wins",
    }

    async def top_users(self, column: str = "cowoncy", limit: int = 10) -> List[Dict[str, Any]]:
        assert self.conn is not None
        if column not in self._LB_COLUMNS:
            column = "cowoncy"
        cur = await self.conn.execute(
            f"SELECT user_id, username, {column} AS value FROM users ORDER BY {column} DESC, user_id ASC LIMIT ?",
            (int(limit),),
        )
        return [dict(r) for r in await cur.fetchall()]

    async def get_leaderboard_page(
        self, column: str = "huntbot_essence", page: int = 1, per_page: int = 10
    ) -> Tuple[List[Dict[str, Any]], int, int]:
        """Return (rows, total_players, clamped_page)."""
        assert self.conn is not None
        if column not in self._LB_COLUMNS:
            column = "huntbot_essence"
        cur_cnt = await self.conn.execute("SELECT COUNT(*) FROM users")
        total = int((await cur_cnt.fetchone())[0])
        total_pages = max(1, (total + per_page - 1) // per_page)
        safe_page = max(1, min(total_pages, int(page)))
        offset = (safe_page - 1) * per_page
        cur = await self.conn.execute(
            f"SELECT user_id, username, {column} AS value FROM users "
            f"ORDER BY {column} DESC, user_id ASC LIMIT ? OFFSET ?",
            (int(per_page), int(offset)),
        )
        return [dict(r) for r in await cur.fetchall()], total, safe_page

    async def get_user_rank(self, user_id: int, column: str = "huntbot_essence") -> Tuple[int, int, int]:
        """Return (rank_1_based, total_players, user_value)."""
        assert self.conn is not None
        if column not in self._LB_COLUMNS:
            column = "huntbot_essence"
        await self.ensure_user(user_id)
        cur_u = await self.conn.execute(f"SELECT {column} FROM users WHERE user_id = ?", (user_id,))
        val = int((await cur_u.fetchone())[0])
        cur_cnt = await self.conn.execute("SELECT COUNT(*) FROM users")
        total = int((await cur_cnt.fetchone())[0])
        cur_better = await self.conn.execute(
            f"SELECT COUNT(*) FROM users WHERE {column} > ? OR ({column} = ? AND user_id < ?)",
            (val, val, user_id),
        )
        rank = int((await cur_better.fetchone())[0]) + 1
        return rank, max(1, total), val

    async def get_bot_stats(self) -> Dict[str, int]:
        assert self.conn is not None
        c1 = await self.conn.execute(
            "SELECT COUNT(*), COALESCE(SUM(cowoncy), 0), COALESCE(SUM(total_hunts), 0) FROM users"
        )
        users, cash, hunts = await c1.fetchone()
        c2 = await self.conn.execute("SELECT COUNT(*) FROM synced_emojis")
        emojis = (await c2.fetchone())[0]
        c3 = await self.conn.execute("SELECT COALESCE(SUM(count), 0) FROM zoo")
        animals = (await c3.fetchone())[0]
        return {
            "users": int(users),
            "total_cowoncy": int(cash),
            "total_hunts": int(hunts),
            "synced_emojis": int(emojis),
            "total_animals": int(animals),
        }

    # Suggestions & Rules
    async def save_suggestion(self, user_id: int, guild_id: Optional[int], message: str) -> int:
        assert self.conn is not None
        cur = await self.conn.execute(
            "INSERT INTO suggestions (user_id, guild_id, message, created_at) VALUES (?, ?, ?, ?)",
            (int(user_id), int(guild_id) if guild_id else None, message[:1500], int(time.time())),
        )
        await self.conn.commit()
        return int(cur.lastrowid)

    async def set_rules_agreement(self, user_id: int, agreed: bool) -> int:
        assert self.conn is not None
        await self.conn.execute(
            """
            INSERT INTO rules_agreements (user_id, agreed, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET agreed = excluded.agreed, updated_at = excluded.updated_at
            """,
            (int(user_id), 1 if agreed else 0, int(time.time())),
        )
        await self.conn.commit()
        return await self.get_rules_agree_count()

    async def get_rules_agreement(self, user_id: int) -> Optional[bool]:
        assert self.conn is not None
        cur = await self.conn.execute("SELECT agreed FROM rules_agreements WHERE user_id = ?", (int(user_id),))
        row = await cur.fetchone()
        return bool(row[0]) if row else None

    async def get_rules_agree_count(self) -> int:
        assert self.conn is not None
        cur = await self.conn.execute("SELECT COUNT(*) FROM rules_agreements WHERE agreed = 1")
        return int((await cur.fetchone())[0])

    async def delete_weapon(self, user_id: int, weapon_id: int) -> Optional[Dict[str, Any]]:
        assert self.conn is not None
        cur = await self.conn.execute("SELECT * FROM weapons WHERE id = ? AND user_id = ?", (int(weapon_id), int(user_id)))
        row = await cur.fetchone()
        if not row:
            return None
        await self.conn.execute("DELETE FROM weapons WHERE id = ? AND user_id = ?", (int(weapon_id), int(user_id)))
        await self.conn.commit()
        return dict(row)

    # Synced Emojis
    async def save_synced_emoji(self, name: str, discord_id: str, animated: bool, tag: str, source_id: str = "") -> None:
        assert self.conn is not None
        await self.conn.execute(
            """
            INSERT INTO synced_emojis (name, discord_id, animated, tag, source_id, synced_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(name) DO UPDATE SET
                discord_id = excluded.discord_id,
                animated = excluded.animated,
                tag = excluded.tag,
                source_id = excluded.source_id,
                synced_at = excluded.synced_at
            """,
            (name, str(discord_id), 1 if animated else 0, tag, str(source_id), int(time.time())),
        )
        await self.conn.commit()

    async def load_synced_emojis(self) -> Dict[str, str]:
        assert self.conn is not None
        cur = await self.conn.execute("SELECT name, tag FROM synced_emojis")
        return {str(r["name"]): str(r["tag"]) for r in await cur.fetchall()}

    # Weapons
    async def add_weapon(self, user_id: int, weapon_name: str, rarity: str, power: int) -> int:
        assert self.conn is not None
        cur = await self.conn.execute(
            "INSERT INTO weapons (user_id, weapon_name, rarity, power) VALUES (?, ?, ?, ?)",
            (user_id, weapon_name, rarity, int(power)),
        )
        await self.conn.commit()
        return int(cur.lastrowid)

    async def get_weapons(self, user_id: int) -> List[Dict[str, Any]]:
        assert self.conn is not None
        cur = await self.conn.execute(
            "SELECT * FROM weapons WHERE user_id = ? ORDER BY power DESC, id ASC",
            (user_id,),
        )
        return [dict(r) for r in await cur.fetchall()]

    async def equip_weapon(self, user_id: int, weapon_id: int, slot: int = 1) -> Optional[Dict[str, Any]]:
        assert self.conn is not None
        cur = await self.conn.execute("SELECT * FROM weapons WHERE id = ? AND user_id = ?", (weapon_id, user_id))
        row = await cur.fetchone()
        if not row:
            return None
        await self.conn.execute("UPDATE weapons SET equipped_slot = NULL WHERE user_id = ? AND equipped_slot = ?", (user_id, slot))
        await self.conn.execute("UPDATE weapons SET equipped_slot = ? WHERE id = ?", (slot, weapon_id))
        await self.conn.commit()
        return dict(row)

    async def upgrade_weapon(self, user_id: int, weapon_id: int, power_boost: int = 10) -> Optional[Dict[str, Any]]:
        assert self.conn is not None
        cur = await self.conn.execute("SELECT * FROM weapons WHERE id = ? AND user_id = ?", (weapon_id, user_id))
        row = await cur.fetchone()
        if not row:
            return None
        new_lvl = int(row["level"]) + 1
        new_pwr = int(row["power"]) + power_boost
        await self.conn.execute("UPDATE weapons SET level = ?, power = ? WHERE id = ?", (new_lvl, new_pwr, weapon_id))
        await self.conn.commit()
        cur2 = await self.conn.execute("SELECT * FROM weapons WHERE id = ?", (weapon_id,))
        return dict(await cur2.fetchone())

    # Pet nickname / description
    async def set_pet_meta(self, user_id: int, animal_key: str, nickname: Optional[str] = None, description: Optional[str] = None) -> None:
        assert self.conn is not None
        cur = await self.conn.execute("SELECT nickname, description FROM pet_meta WHERE user_id = ? AND animal_key = ?", (user_id, animal_key))
        row = await cur.fetchone()
        nick = nickname if nickname is not None else (row["nickname"] if row else None)
        desc = description if description is not None else (row["description"] if row else None)
        await self.conn.execute(
            """
            INSERT INTO pet_meta (user_id, animal_key, nickname, description)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(user_id, animal_key) DO UPDATE SET nickname = excluded.nickname, description = excluded.description
            """,
            (user_id, animal_key, nick, desc),
        )
        await self.conn.commit()

    async def get_pet_meta(self, user_id: int, animal_key: str) -> Dict[str, Any]:
        assert self.conn is not None
        cur = await self.conn.execute("SELECT nickname, description FROM pet_meta WHERE user_id = ? AND animal_key = ?", (user_id, animal_key))
        row = await cur.fetchone()
        return dict(row) if row else {"nickname": None, "description": None}

    # Pending marriages
    async def set_pending_marriage(self, target_id: int, proposer_id: int, ring_id: str) -> None:
        assert self.conn is not None
        await self.conn.execute(
            """
            INSERT INTO pending_marriages (target_id, proposer_id, ring_id, created_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(target_id) DO UPDATE SET proposer_id = excluded.proposer_id, ring_id = excluded.ring_id, created_at = excluded.created_at
            """,
            (target_id, proposer_id, str(ring_id), int(time.time())),
        )
        await self.conn.commit()

    async def pop_pending_marriage(self, target_id: int) -> Optional[Dict[str, Any]]:
        assert self.conn is not None
        cur = await self.conn.execute("SELECT * FROM pending_marriages WHERE target_id = ?", (target_id,))
        row = await cur.fetchone()
        if not row:
            return None
        await self.conn.execute("DELETE FROM pending_marriages WHERE target_id = ?", (target_id,))
        await self.conn.commit()
        return dict(row)

    # User prefs (color & wallpaper)
    async def get_user_prefs(self, user_id: int) -> Dict[str, str]:
        assert self.conn is not None
        cur = await self.conn.execute("SELECT profile_color, wallpaper FROM user_prefs WHERE user_id = ?", (user_id,))
        row = await cur.fetchone()
        return dict(row) if row else {"profile_color": "#7dbceb", "wallpaper": "Default"}

    async def set_user_pref(self, user_id: int, field: str, value: str) -> None:
        if field not in ("profile_color", "wallpaper"):
            raise ValueError("Invalid pref field")
        assert self.conn is not None
        prefs = await self.get_user_prefs(user_id)
        prefs[field] = value
        await self.conn.execute(
            """
            INSERT INTO user_prefs (user_id, profile_color, wallpaper)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET profile_color = excluded.profile_color, wallpaper = excluded.wallpaper
            """,
            (user_id, prefs["profile_color"], prefs["wallpaper"]),
        )
        await self.conn.commit()

    # Guild settings (prefix, disabled commands, censor)
    async def get_guild_prefix(self, guild_id: int) -> Optional[str]:
        assert self.conn is not None
        cur = await self.conn.execute("SELECT prefix FROM guild_settings WHERE guild_id = ?", (guild_id,))
        row = await cur.fetchone()
        return row["prefix"] if row and row["prefix"] else None

    async def set_guild_prefix(self, guild_id: int, prefix: str) -> None:
        assert self.conn is not None
        await self.conn.execute(
            """
            INSERT INTO guild_settings (guild_id, prefix)
            VALUES (?, ?)
            ON CONFLICT(guild_id) DO UPDATE SET prefix = excluded.prefix
            """,
            (guild_id, prefix),
        )
        await self.conn.commit()

    async def get_guild_settings(self, guild_id: int) -> Dict[str, Any]:
        assert self.conn is not None
        cur = await self.conn.execute("SELECT prefix, disabled_cmds_json, censor_enabled FROM guild_settings WHERE guild_id = ?", (guild_id,))
        row = await cur.fetchone()
        if not row:
            return {"prefix": None, "disabled": [], "censor": False}
        return {"prefix": row["prefix"], "disabled": json.loads(row["disabled_cmds_json"] or "[]"), "censor": bool(row["censor_enabled"])}

    async def set_command_enabled(self, guild_id: int, cmd_name: str, enabled: bool) -> List[str]:
        assert self.conn is not None
        settings = await self.get_guild_settings(guild_id)
        disabled = set(settings["disabled"])
        if enabled:
            disabled.discard(cmd_name.lower())
        else:
            disabled.add(cmd_name.lower())
        arr = sorted(disabled)
        await self.conn.execute(
            """
            INSERT INTO guild_settings (guild_id, disabled_cmds_json)
            VALUES (?, ?)
            ON CONFLICT(guild_id) DO UPDATE SET disabled_cmds_json = excluded.disabled_cmds_json
            """,
            (guild_id, json.dumps(arr)),
        )
        await self.conn.commit()
        return arr

    async def set_guild_censor(self, guild_id: int, enabled: bool) -> None:
        assert self.conn is not None
        await self.conn.execute(
            """
            INSERT INTO guild_settings (guild_id, censor_enabled)
            VALUES (?, ?)
            ON CONFLICT(guild_id) DO UPDATE SET censor_enabled = excluded.censor_enabled
            """,
            (guild_id, 1 if enabled else 0),
        )
        await self.conn.commit()


if __name__ == "__main__":
    import sys

    target = sys.argv[1] if len(sys.argv) > 1 else "owo_bot.db"
    init_sync_db(target)
    print(f"Initialized SQLite database at {target}")
