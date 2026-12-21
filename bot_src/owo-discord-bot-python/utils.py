"""Helper utilities for OwO Discord Bot clone."""
from __future__ import annotations

import datetime
import random
import re
from typing import Optional

from config import OWNER_ID

OWN_MAX_BET = 250_000


def is_owner(user_id: int) -> bool:
    return int(user_id) == int(OWNER_ID)


def fmt_num(n: int) -> str:
    return f"{int(n):,}"


def today_key() -> str:
    return datetime.datetime.utcnow().strftime("%Y-%m-%d")


def parse_amount(raw: Optional[str], balance: int, owner: bool = False, max_bet: Optional[int] = None) -> Optional[int]:
    if not raw:
        return None
    s = raw.strip().lower().replace(",", "")
    if s in ("all", "max"):
        if owner and max_bet:
            return max_bet
        return min(balance, max_bet) if max_bet else balance
    if s == "half":
        amt = max(1, balance // 2)
        return min(amt, max_bet) if max_bet else amt
    m = re.fullmatch(r"(\d+(?:\.\d+)?)([kmb]?)", s)
    if not m:
        return None
    num = float(m.group(1))
    mult = {"": 1, "k": 1_000, "m": 1_000_000, "b": 1_000_000_000}[m.group(2)]
    val = int(num * mult)
    if val <= 0:
        return None
    if max_bet and not owner:
        val = min(val, max_bet)
    return val


def owoify(text: str) -> str:
    faces = [" (・`ω´・)", " ;;w;;", " owo", " UwU", " >w<", " ^w^"]
    out = re.sub(r"[rl]", "w", text)
    out = re.sub(r"[RL]", "W", out)
    out = re.sub(r"n([aeiou])", r"ny\1", out)
    out = re.sub(r"N([aeiou])", r"Ny\1", out)
    out = re.sub(r"N([AEIOU])", r"NY\1", out)
    out = out.replace("ove", "uv").replace("OVE", "UV")
    out = out + random.choice(faces)
    return out


def has_full_luck(user_id: int, user_row: dict) -> bool:
    """Owner always has 100% luck; other users can receive luck_override=100 from owner."""
    if is_owner(user_id):
        return True
    override = user_row.get("luck_override")
    return override is not None and int(override) >= 100


def effective_luck_pct(user_id: int, user_row: dict) -> int:
    if is_owner(user_id):
        return 100
    override = user_row.get("luck_override")
    if override is not None:
        return max(0, min(100, int(override)))
    return min(95, int(user_row.get("pray_points", 0)))


def weighted_choice(items, weight_key="weight"):
    total = sum(item[weight_key] for item in items)
    r = random.uniform(0, total)
    upto = 0.0
    for item in items:
        upto += item[weight_key]
        if upto >= r:
            return item
    return items[-1]
