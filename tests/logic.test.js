import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { COMMANDS, OFFICIAL_MEMES } from '../public/js/data.js';
import {
  countSaved,
  createEmptySaved,
  emojiCdnUrl,
  emojiTag,
  filterCommands,
  filterEmojis,
  filterMedia,
  isSaved,
  owoifyText,
  simulateReply,
  toggleSaved,
} from '../public/js/logic.js';

const OFFICIAL_EMOJIS = JSON.parse(
  fs.readFileSync(new URL('../public/js/official-emojis.json', import.meta.url), 'utf8')
);

test('official dataset contains real Discord-OwO-Bot emojis and rings', () => {
  assert.ok(OFFICIAL_EMOJIS.length >= 1300);
  const animated = OFFICIAL_EMOJIS.filter((e) => e.a);
  assert.ok(animated.length >= 400);

  const cowoncy = OFFICIAL_EMOJIS.find((e) => e.id === '416043450337853441');
  assert.ok(cowoncy);
  assert.equal(emojiTag(cowoncy), '<:cowoncy:416043450337853441>');
  assert.equal(
    emojiCdnUrl(cowoncy.id, Boolean(cowoncy.a), 128),
    'https://cdn.discordapp.com/emojis/416043450337853441.png?size=128&quality=lossless'
  );

  const owoCry = OFFICIAL_EMOJIS.find((e) => e.id === '1112982715449495592');
  assert.ok(owoCry);
  assert.equal(emojiTag(owoCry), '<a:owo_cry:1112982715449495592>');
  assert.match(emojiCdnUrl(owoCry.id, Boolean(owoCry.a), 512), /\.gif\?size=512/);
});

test('filterCommands filters by category and alias search', () => {
  const gambling = filterCommands(COMMANDS, { category: 'gambling' });
  assert.ok(gambling.length >= 5);
  assert.ok(gambling.every((c) => c.category === 'gambling'));

  const byAlias = filterCommands(COMMANDS, { query: 'cf' });
  assert.ok(byAlias.some((c) => c.id === 'coinflip'));

  const none = filterCommands(COMMANDS, { query: 'zzzznotacommand' });
  assert.equal(none.length, 0);
});

test('filterEmojis handles official groups, animated filter, and ID search', () => {
  const ranks = filterEmojis(OFFICIAL_EMOJIS, { group: 'ranks' });
  assert.equal(ranks.length, 14);

  const gems = filterEmojis(OFFICIAL_EMOJIS, { group: 'gems' });
  assert.equal(gems.length, 35);

  const rings = filterEmojis(OFFICIAL_EMOJIS, { group: 'rings' });
  assert.equal(rings.length, 7);

  const animatedOnly = filterEmojis(OFFICIAL_EMOJIS, { group: 'animated' });
  assert.ok(animatedOnly.length >= 400);
  assert.ok(animatedOnly.every((e) => e.a === 1));

  const byId = filterEmojis(OFFICIAL_EMOJIS, { query: '417473893368987649' });
  assert.equal(byId.length, 1);
  assert.equal(byId[0].name, 'slot_gif');
});

test('filterMedia filters official memes and featured animated GIFs', () => {
  assert.equal(OFFICIAL_MEMES.length, 8);
  const drake = filterMedia(OFFICIAL_MEMES, { kind: 'meme', query: 'drake' });
  assert.equal(drake.length, 1);
  assert.equal(drake[0].image, '/assets/official/memes/drake.jpg');
});

test('owoifyText converts English text to OwO style', () => {
  const out = owoifyText('Hello really lovely friend');
  assert.match(out, /Hewwo/);
  assert.match(out, /weawwy/);
  assert.match(out, /fwiend/);
  assert.match(out, /(OwO|UwU|>w<|\^w\^|:3)$/);
});

test('simulateReply uses official Discord emoji tags and deterministic rng', () => {
  const huntCmd = COMMANDS.find((c) => c.id === 'hunt');
  const fabled = simulateReply(huntCmd, () => 0.995);
  assert.match(fabled, /Fabled/);
  assert.match(fabled, /<a:fabled:438857004493307907>/);

  const slotsCmd = COMMANDS.find((c) => c.id === 'slots');
  const winSlots = simulateReply(slotsCmd, () => 0.9);
  assert.match(winSlots, /<a:slot_gif:417473893368987649>/);
  assert.match(winSlots, /won/);

  const shopCmd = COMMANDS.find((c) => c.id === 'shop');
  assert.match(shopCmd.replyTemplate, /Common Ring — \*\*10\*\*/);
  assert.match(shopCmd.replyTemplate, /Fabled Ring — \*\*10,000,000\*\*/);
});

test('toggleSaved immutably saves and removes official bookmarks', () => {
  let saved = createEmptySaved();
  assert.equal(countSaved(saved), 0);

  saved = toggleSaved(saved, 'commands', 'hunt');
  saved = toggleSaved(saved, 'emojis', '416043450337853441');
  saved = toggleSaved(saved, 'media', 'meme-drake');

  assert.equal(countSaved(saved), 3);
  assert.equal(isSaved(saved, 'commands', 'hunt'), true);
  assert.equal(isSaved(saved, 'emojis', '416043450337853441'), true);
  assert.equal(isSaved(saved, 'media', 'meme-drake'), true);

  saved = toggleSaved(saved, 'commands', 'hunt');
  assert.equal(isSaved(saved, 'commands', 'hunt'), false);
  assert.equal(countSaved(saved), 2);
});
