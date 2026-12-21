// Pure, DOM-free logic module for filtering official OwO Bot commands,
// Discord CDN emojis, official media, live reply simulation, owoify, and saved state.
// Shared directly between browser ES modules and Node.js unit tests (node:test).

export function normalizeQuery(query) {
  return String(query || '').trim().toLowerCase();
}

export function emojiTag(item) {
  if (!item || !item.id || !item.name) return '';
  return `<${item.a ? 'a' : ''}:${item.name}:${item.id}>`;
}

export function emojiCdnUrl(id, animated = false, size = 128) {
  const ext = animated ? 'gif' : 'png';
  return `https://cdn.discordapp.com/emojis/${id}.${ext}?size=${size}&quality=lossless`;
}

export function filterCommands(commands, { category = 'all', query = '' } = {}) {
  const q = normalizeQuery(query);
  return commands.filter((cmd) => {
    if (category !== 'all' && cmd.category !== category) return false;
    if (!q) return true;
    const aliases = (cmd.aliases || []).join(' ');
    const haystack = `${cmd.name} ${cmd.syntax} ${aliases} ${cmd.category} ${cmd.summary}`.toLowerCase();
    return haystack.includes(q);
  });
}

export function filterEmojis(emojis, { group = 'all', animatedOnly = false, query = '' } = {}) {
  const q = normalizeQuery(query);
  return emojis.filter((item) => {
    if (group === 'animated') {
      if (!item.a) return false;
    } else if (group !== 'all' && item.g !== group) {
      return false;
    }
    if (animatedOnly && !item.a) return false;
    if (!q) return true;
    const haystack = `${item.label || ''} ${item.name || ''} ${item.id || ''} ${item.meta || ''} ${item.g || ''} ${item.a ? 'animated gif' : 'static png'}`.toLowerCase();
    return haystack.includes(q);
  });
}

export function filterMedia(mediaItems, { kind = 'all', query = '' } = {}) {
  const q = normalizeQuery(query);
  return mediaItems.filter((item) => {
    if (kind !== 'all' && item.kind !== kind) return false;
    if (!q) return true;
    const haystack = `${item.name} ${item.tag || ''} ${item.caption || ''} ${item.description || ''} ${item.command || ''} ${item.kind}`.toLowerCase();
    return haystack.includes(q);
  });
}

export function owoifyText(input) {
  const text = String(input || '').trim();
  if (!text) return 'Hewwo fwiend! Type something to owoify OwO';
  const transformed = text
    .replace(/[rl]/g, 'w')
    .replace(/[RL]/g, 'W')
    .replace(/n([aeiou])/g, 'ny$1')
    .replace(/N([aeiou])/g, 'Ny$1')
    .replace(/N([AEIOU])/g, 'NY$1')
    .replace(/ove/g, 'uv')
    .replace(/OVE/g, 'UV');
  const suffixes = [' OwO', ' UwU', ' >w<', ' ^w^', ' :3'];
  const idx = text.length % suffixes.length;
  return `${transformed}${suffixes[idx]}`;
}

function pick(list, rng) {
  const r = Math.min(0.999999, Math.max(0, rng()));
  return list[Math.floor(r * list.length)];
}

const E = {
  cowoncy: '<:cowoncy:416043450337853441>',
  box: '<:box:427352600476647425>',
  boxopen: '<a:boxopen:427019823747301377>',
  crate: '<:crate:523771259302182922>',
  cookie: '<a:cookieeat:423020737364885525>',
  shard: '<:weaponshard:655902978712272917>',
  essence: '<a:essence:451638978299428875>',
  slotGif: '<a:slot_gif:417473893368987649>',
  coinflip: '<a:coinflip:436677458339823636>',
  head: '<:head:436677933977960478>',
  tail: '<:tail:436677926398853120>',
  owoWoah: '<:owo_woah:1171297059429691412>',
  owoCry: '<a:owo_cry:1112982715449495592>',
  rCommon: '<:common:416520037713838081>',
  rUncommon: '<:uncommon:416520056269176842>',
  rRare: '<:rare:416520066629107712>',
  rEpic: '<:epic:416520722987614208>',
  rMythic: '<:mythic:416520808501084162>',
  rLegend: '<a:legendary:417955061801680909>',
  rFabled: '<a:fabled:438857004493307907>',
  cgem1: '<:cgem1:492572122120585240>',
  ugem1: '<:ugem1:492572122514980864>',
  rgem1: '<:rgem1:492572122888011776>',
  lgem1: '<a:lgem1:492572124251422720>',
  fgem1: '<a:fgem1:492572124070936586>',
};

export function simulateReply(command, rng = Math.random, inputText = '') {
  const type = command?.simulatorType;
  if (!type) {
    return command?.replyTemplate || '';
  }

  if (type === 'cowoncy') {
    const amount = Math.floor(rng() * 145000) + 500;
    return `${E.cowoncy} **| @You**, you currently have **__${amount.toLocaleString('en-US')}__ cowoncy!**`;
  }

  if (type === 'daily') {
    const streak = Math.floor(rng() * 45) + 1;
    const base = 850 + Math.floor(rng() * 550);
    const bonus = streak * 25;
    const box = rng() > 0.65 ? `\n${E.box} **|** Bonus drop: **1x Lootbox!**` : '';
    return `${E.cowoncy} **| @You**, you got your daily **__${(base + bonus).toLocaleString('en-US')}__ cowoncy!**\n⏱️ **|** Current streak: **${streak} days** (+${bonus} bonus)${box}\n⏭️ **|** Next daily in: **23h 59m 59s**`;
  }

  if (type === 'hunt') {
    const roll = rng();
    let tier = 'Common';
    let badge = E.rCommon;
    let pool = ['🐝 Bee', '🐛 Bug', '🐌 Snail', '🪲 Beetle', '🦋 Butterfly'];
    if (roll > 0.99) {
      tier = 'Fabled';
      badge = E.rFabled;
      pool = ['BOAR 🐗', 'EAGLE 🦅', 'FROG 🐸', 'GORILLA 🦍', 'WOLF 🐺'];
    } else if (roll > 0.96) {
      tier = 'Legendary';
      badge = E.rLegend;
      pool = ['🦌 Deer', '🦊 Fox', '🦁 Lion', '🦉 Owl', '🦑 Squid'];
    } else if (roll > 0.9) {
      tier = 'Mythical';
      badge = E.rMythic;
      pool = ['🐉 Dragon', '🦄 Unicorn', '👻 Ghost', '🕊️ Dove'];
    } else if (roll > 0.78) {
      tier = 'Epic';
      badge = E.rEpic;
      pool = ['🐊 Crocodile', '🐯 Tiger', '🐧 Penguin', '🐳 Whale'];
    } else if (roll > 0.56) {
      tier = 'Rare';
      badge = E.rRare;
      pool = ['🐑 Sheep', '🐷 Pig', '🐮 Cow', '🐶 Dog', '🐱 Cat'];
    } else if (roll > 0.3) {
      tier = 'Uncommon';
      badge = E.rUncommon;
      pool = ['🐥 Chick', '🐭 Mouse', '🐔 Chicken', '🐇 Rabbit', '🐿️ Chipmunk'];
    }
    const pet = pick(pool, rng);
    const xp = tier === 'Common' ? 5 : tier === 'Uncommon' ? 15 : tier === 'Rare' ? 35 : 120;
    return `🌱 **| @You** spent ${E.cowoncy} **5** and caught a ${badge} **${tier} ${pet}**!\n+${xp} XP · Gem durability: [${Math.floor(rng() * 24) + 1}/25]`;
  }

  if (type === 'slots') {
    const symbols = [
      { e: '<:eggplant:417475705719226369>', mult: 1 },
      { e: '<:heart:417475705899712522>', mult: 2 },
      { e: '<:cherry:417475705178161162>', mult: 3 },
      { e: '<:cowoncy:417475705912426496>', mult: 4 },
      { e: '<:o_:417475705899843604>', mult: 10 },
    ];
    const bet = 500;
    const forceMatch = rng() > 0.58;
    const s1 = pick(symbols, rng);
    const s2 = forceMatch ? s1 : pick(symbols, rng);
    const s3 = forceMatch ? s1 : pick(symbols, rng);
    const won = s1.e === s2.e && s2.e === s3.e;
    const payout = won ? bet * s1.mult : 0;
    const outcome = won
      ? `→ won ${E.cowoncy} **${payout.toLocaleString('en-US')}!** (${s1.mult}x)`
      : `→ won nothing... ${E.owoCry}`;
    return `${E.slotGif} **SLOTS**\n[ ${s1.e} ${s2.e} ${s3.e} ] **@You** bet **${bet}**\n${outcome}`;
  }

  if (type === 'coinflip') {
    const bet = 1000;
    const picked = rng() > 0.5 ? 'heads' : 'tails';
    const landed = rng() > 0.5 ? 'heads' : 'tails';
    const face = landed === 'heads' ? E.head : E.tail;
    const won = picked === landed;
    return `**@You** spent ${E.cowoncy} **${bet.toLocaleString('en-US')}** and chose **${picked}**\nThe coin spins... ${E.coinflip} and lands on ${face} **${landed}**!\n${won ? `You won ${E.cowoncy} **${(bet * 2).toLocaleString('en-US')}**!! ${E.owoWoah}` : `You lost it all... ${E.owoCry}`}`;
  }

  if (type === 'blackjack') {
    const player = 15 + Math.floor(rng() * 7);
    const dealer = 16 + Math.floor(rng() * 6);
    const result =
      player > 21
        ? `Bust! Dealer wins. ${E.owoCry}`
        : player > dealer
          ? `You beat the dealer! +${E.cowoncy} 2,000`
          : player === dealer
            ? 'Push! Bet returned.'
            : 'Dealer wins this round.';
    return `**@You** bet ${E.cowoncy} **1,000**\n**Dealer:** ${dealer}\n**You:** ${player}\n\n→ **${result}**`;
  }

  if (type === 'lootbox') {
    const gems = [
      `${E.cgem1} **Common Hunting Gem** (\`051\`)`,
      `${E.ugem1} **Uncommon Hunting Gem** (\`052\`)`,
      `${E.rgem1} **Rare Hunting Gem** (\`053\`)`,
      `${E.lgem1} **Legendary Hunting Gem** (\`056\`)`,
      `${E.fgem1} **Fabled Hunting Gem** (\`057\`)`,
    ];
    return `${E.boxopen} **| @You** opens a lootbox...\nYou found a ${pick(gems, rng)}!`;
  }

  if (type === 'crate') {
    const weapons = [
      'Common Bow (58% · None)',
      'Rare Healing Staff (76% · Regen)',
      'Epic Greatsword (84% · Flame)',
      'Mythical Vanguard\'s Banner (92% · Lifesteal)',
    ];
    return `${E.crate} **| @You** opens a weapon crate...\n⚔️ You found **${pick(weapons, rng)}**!`;
  }

  if (type === 'battle') {
    const won = rng() > 0.35;
    const turns = 2 + Math.floor(rng() * 5);
    return won
      ? `⚔️ **@You** defeated **Wild Team** in **${turns} turns**!\n🐉 Dragon survived with ${80 + Math.floor(rng() * 140)} HP · **+${110 + turns * 12} XP**`
      : `⚔️ **@You** lost to **Wild Team** after **${turns} turns**. ${E.owoCry}\nTip: Try equipping a Healing Staff or leveling your pets!`;
  }

  if (type === 'ship') {
    const pct = Math.floor(rng() * 101);
    const filled = Math.round(pct / 10);
    const bar = '█'.repeat(filled) + '░'.repeat(10 - filled);
    const note = pct >= 85 ? 'Soulmate energy!' : pct >= 60 ? 'Super cute match!' : pct >= 35 ? 'Good friends vibe.' : 'Better as rivals?';
    return `💞 **@You** × **@Friend**\n\`${bar}\` **${pct}%** — *${note}*`;
  }

  if (type === 'pray') {
    const luck = 10 + Math.floor(rng() * 40);
    return `🙏 **| @You** prays for **@Friend**...\n✨ **@Friend** now has **+1** luck point! *(Total: ${luck})*`;
  }

  if (type === 'curse') {
    const luck = Math.floor(rng() * 20);
    return `👻 **| @You** puts a curse on **@Friend**!\n😈 Luck decreased by **-1** *(Total: ${luck})*`;
  }

  if (type === 'give') {
    const amt = (Math.floor(rng() * 10) + 1) * 500;
    return `${E.cowoncy} **| @You** sent **${amt.toLocaleString('en-US')} cowoncy** to **@Friend**!`;
  }

  if (type === '8ball') {
    const answers = [
      'It is certain!',
      'Signs point to yes!',
      'Ask again after your next daily.',
      'Definitely — go spin slots!',
      'Outlook not so good... QwQ',
      'My owl eyes say maybe.',
      'Without a doubt!',
      'Better not tell you now.',
    ];
    return `🎱 **| Magic 8-Ball says:**\n→ **${pick(answers, rng)}**`;
  }

  if (type === 'roll') {
    const n = 1 + Math.floor(rng() * 20);
    return `🎲 **| @You** rolled a **d20** and got... **${n}**!`;
  }

  if (type === 'choose') {
    const raw = String(inputText || '').trim();
    const opts = raw
      ? raw.split(/[|,]/).map((s) => s.trim()).filter(Boolean)
      : ['Hunt', 'Slots', 'Battle', 'Daily'];
    return `🤔 **| @You**, I choose... **${pick(opts, rng)}**!`;
  }

  if (type === 'bell') {
    const score = 10 + Math.floor(rng() * 91);
    const filled = Math.round(score / 10);
    const bar = '█'.repeat(filled) + '░'.repeat(10 - filled);
    const msg = score >= 95 ? 'DING!! You rang the bell!' : score >= 70 ? 'Huge swing!' : 'Keep practicing!';
    return `🔨 **| @You** swings the hammer!\n\`${bar}\` **${score}/100** — *${msg}*`;
  }

  if (type === 'ping') {
    const ms = 24 + Math.floor(rng() * 68);
    return `🏓 **| Pong!** Latency: **${ms}ms** · Shard #${1 + Math.floor(rng() * 32)}`;
  }

  if (type === 'owoify') {
    return owoifyText(inputText || 'Hello friend, let us hunt dragons and collect cowoncy!');
  }

  return command.replyTemplate;
}

export function createEmptySaved() {
  return { commands: [], emojis: [], media: [] };
}

export function toggleSaved(savedState, bucket, id) {
  const safe = {
    commands: Array.isArray(savedState?.commands) ? [...savedState.commands] : [],
    emojis: Array.isArray(savedState?.emojis) ? [...savedState.emojis] : [],
    media: Array.isArray(savedState?.media) ? [...savedState.media] : [],
  };
  if (!safe[bucket]) return safe;
  const idx = safe[bucket].indexOf(id);
  if (idx >= 0) {
    safe[bucket].splice(idx, 1);
  } else {
    safe[bucket].push(id);
  }
  return safe;
}

export function isSaved(savedState, bucket, id) {
  return Boolean(savedState?.[bucket]?.includes(id));
}

export function countSaved(savedState) {
  return (
    (savedState?.commands?.length || 0) +
    (savedState?.emojis?.length || 0) +
    (savedState?.media?.length || 0)
  );
}
