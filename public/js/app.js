import {
  COMMAND_CATEGORIES,
  COMMANDS,
  EMOJI_GROUPS,
  FEATURED_ANIMATED_IDS,
  OFFICIAL_MEMES,
} from './data.js?v=5';
import {
  countSaved,
  createEmptySaved,
  emojiCdnUrl,
  emojiTag,
  filterCommands,
  filterEmojis,
  filterMedia,
  isSaved,
  simulateReply,
  toggleSaved,
} from './logic.js?v=5';

const STORAGE_SAVED_KEY = 'owo-guide-saved-v2';
const STORAGE_THEME_KEY = 'owo-guide-theme-v1';
const EMOJI_PAGE_SIZE = 80;

const state = {
  tab: 'commands',
  commandCategory: 'all',
  emojiGroup: 'all',
  mediaKind: 'all',
  query: '',
  emojiLimit: EMOJI_PAGE_SIZE,
  officialEmojis: [],
  emojisLoaded: false,
  emojisError: false,
  saved: loadSaved(),
  activeCommandId: null,
  deferredInstallPrompt: null,
};

const els = {
  themeToggle: document.getElementById('themeToggle'),
  themeColorMeta: document.getElementById('themeColorMeta'),
  installBtn: document.getElementById('installBtn'),
  globalSearch: document.getElementById('globalSearch'),
  clearSearchBtn: document.getElementById('clearSearchBtn'),
  catalogStats: document.getElementById('catalogStats'),
  desktopSavedCount: document.getElementById('desktopSavedCount'),
  commandFilters: document.getElementById('commandFilters'),
  emojiFilters: document.getElementById('emojiFilters'),
  mediaFilters: document.getElementById('mediaFilters'),
  commandsGrid: document.getElementById('commandsGrid'),
  emojisGrid: document.getElementById('emojisGrid'),
  emojiLoadMoreWrap: document.getElementById('emojiLoadMoreWrap'),
  emojiLoadMoreBtn: document.getElementById('emojiLoadMoreBtn'),
  mediaGrid: document.getElementById('mediaGrid'),
  savedContainer: document.getElementById('savedContainer'),
  commandCountText: document.getElementById('commandCountText'),
  emojiCountText: document.getElementById('emojiCountText'),
  mediaCountText: document.getElementById('mediaCountText'),
  savedSummaryText: document.getElementById('savedSummaryText'),
  clearSavedBtn: document.getElementById('clearSavedBtn'),
  commandDialog: document.getElementById('commandDialog'),
  cmdDialogCategory: document.getElementById('cmdDialogCategory'),
  cmdDialogTitle: document.getElementById('cmdDialogTitle'),
  cmdDialogBody: document.getElementById('cmdDialogBody'),
  closeCmdDialog: document.getElementById('closeCmdDialog'),
  assetDialog: document.getElementById('assetDialog'),
  assetDialogTag: document.getElementById('assetDialogTag'),
  assetDialogTitle: document.getElementById('assetDialogTitle'),
  assetDialogBody: document.getElementById('assetDialogBody'),
  closeAssetDialog: document.getElementById('closeAssetDialog'),
  iosDialog: document.getElementById('iosDialog'),
  closeIosDialog: document.getElementById('closeIosDialog'),
  offlineBanner: document.getElementById('offlineBanner'),
  toast: document.getElementById('toast'),
};

function loadSaved() {
  try {
    const raw = localStorage.getItem(STORAGE_SAVED_KEY);
    if (!raw) return createEmptySaved();
    const parsed = JSON.parse(raw);
    return {
      commands: Array.isArray(parsed.commands) ? parsed.commands : [],
      emojis: Array.isArray(parsed.emojis) ? parsed.emojis : [],
      media: Array.isArray(parsed.media) ? parsed.media : [],
    };
  } catch {
    return createEmptySaved();
  }
}

function persistSaved() {
  try {
    localStorage.setItem(STORAGE_SAVED_KEY, JSON.stringify(state.saved));
  } catch {
    // ignore quota errors
  }
  updateSavedCounts();
}

function updateSavedCounts() {
  els.desktopSavedCount.textContent = String(countSaved(state.saved));
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

// Render Discord markdown + REAL official inline Discord custom emojis (<:name:id> / <a:name:id>)
function formatDiscordLite(text) {
  const escaped = escapeHtml(text);
  return escaped
    .replace(/&lt;(a?):([a-zA-Z0-9_]+):([0-9]+)&gt;/g, (_m, a, name, id) => {
      const url = emojiCdnUrl(id, a === 'a', 48);
      return `<img class="inline-discord-emoji" src="${url}" alt=":${name}:" title=":${name}:" width="18" height="18" loading="lazy" referrerpolicy="no-referrer" />`;
    })
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/__(.+?)__/g, '<u>$1</u>')
    .replace(
      /`([^`]+)`/g,
      '<code class="inline-code">$1</code>'
    )
    .replace(/\*([^*]+)\*/g, '<em>$1</em>');
}

let toastTimer = null;
function showToast(message) {
  els.toast.textContent = message;
  els.toast.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    els.toast.hidden = true;
  }, 2200);
}

async function copyText(text, label = 'Copied') {
  try {
    await navigator.clipboard.writeText(text);
    showToast(`${label}: ${text}`);
  } catch {
    const area = document.createElement('textarea');
    area.value = text;
    area.style.position = 'fixed';
    area.style.opacity = '0';
    document.body.appendChild(area);
    area.select();
    document.execCommand('copy');
    document.body.removeChild(area);
    showToast(`${label}: ${text}`);
  }
}

async function downloadFile(url, filename) {
  try {
    const res = await fetch(url, { referrerPolicy: 'no-referrer' });
    if (!res.ok) throw new Error('Network error');
    const blob = await res.blob();
    const objectUrl = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = objectUrl;
    link.download = filename;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    setTimeout(() => URL.revokeObjectURL(objectUrl), 1500);
    showToast(`Downloaded ${filename}`);
  } catch {
    // Fallback direct link download
    const link = document.createElement('a');
    link.href = url;
    link.download = filename;
    link.target = '_blank';
    link.rel = 'noopener noreferrer';
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    showToast(`Opened ${filename}`);
  }
}

function bookmarkIconSvg() {
  return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m19 21-7-4-7 4V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v16z"></path></svg>`;
}

function buildOfficialMediaList() {
  const byId = new Map(state.officialEmojis.map((e) => [e.id, e]));
  const featuredGifs = FEATURED_ANIMATED_IDS.map((id) => byId.get(id))
    .filter(Boolean)
    .map((e) => ({
      id: `gif-${e.id}`,
      kind: 'gif',
      emojiId: e.id,
      emojiName: e.name,
      animated: Boolean(e.a),
      name: e.label,
      tag: e.a ? 'Animated GIF' : 'Official PNG',
      command: emojiTag(e),
      image: emojiCdnUrl(e.id, Boolean(e.a), 128),
      downloadUrl: emojiCdnUrl(e.id, Boolean(e.a), 512),
      downloadName: `owo-${e.name}.${e.a ? 'gif' : 'png'}`,
      caption: emojiTag(e),
      description: `${e.meta} · Real Discord CDN asset from official OwO Bot.`,
    }));
  return [...OFFICIAL_MEMES, ...featuredGifs];
}

function updateStatsBanner() {
  const totalE = state.officialEmojis.length || 1349;
  const totalG = state.officialEmojis.length
    ? state.officialEmojis.filter((e) => e.a).length
    : 431;
  els.catalogStats.textContent = `${COMMANDS.length} commands · ${totalE.toLocaleString('en-US')} official emojis (${totalG} GIFs) · ${OFFICIAL_MEMES.length} meme templates`;
}

function renderFilterBars() {
  if (els.commandFilters) {
    els.commandFilters.innerHTML = COMMAND_CATEGORIES.map((cat) => {
      const active = state.commandCategory === cat.id;
      return `<button type="button" class="filter-btn ${active ? 'is-active' : ''}" data-category="${cat.id}" role="tab" aria-selected="${active}">${escapeHtml(cat.label)}</button>`;
    }).join('');
  }

  if (els.emojiFilters) {
    els.emojiFilters.innerHTML = EMOJI_GROUPS.map((grp) => {
      const active = state.emojiGroup === grp.id;
      return `<button type="button" class="filter-btn ${active ? 'is-active' : ''}" data-group="${grp.id}" role="tab" aria-selected="${active}">${escapeHtml(grp.label)}</button>`;
    }).join('');
  }

  if (els.mediaFilters) {
    els.mediaFilters.querySelectorAll('.filter-btn').forEach((btn) => {
      const active = btn.dataset.kind === state.mediaKind;
      btn.classList.toggle('is-active', active);
      btn.setAttribute('aria-selected', String(active));
    });
  }
}

function renderCommandCard(cmd) {
  const saved = isSaved(state.saved, 'commands', cmd.id);
  const aliasText = cmd.aliases.length ? `Aliases: ${cmd.aliases.join(', ')}` : 'No aliases';
  return `
    <article class="cmd-card">
      <div class="cmd-card-head">
        <button type="button" class="cmd-open-btn" data-open-cmd="${cmd.id}" aria-label="View details and live reply for ${escapeHtml(cmd.syntax)}">
          <span class="cmd-syntax">${escapeHtml(cmd.syntax)}</span>
          <span class="cmd-meta-line">${escapeHtml(cmd.category)} · ${escapeHtml(cmd.cooldown)} · ${escapeHtml(cmd.cost)}</span>
        </button>
        <button
          type="button"
          class="save-toggle ${saved ? 'is-saved' : ''}"
          data-save-bucket="commands"
          data-save-id="${cmd.id}"
          aria-pressed="${saved}"
          aria-label="${saved ? 'Remove' : 'Save'} ${escapeHtml(cmd.name)} command"
        >
          ${bookmarkIconSvg()}
        </button>
      </div>
      <p class="cmd-summary">${formatDiscordLite(cmd.summary)}</p>
      <div class="reply-preview">
        <div class="reply-preview-head">${escapeHtml(cmd.replyHeader)}</div>
        <div class="reply-preview-body">${formatDiscordLite(cmd.replyTemplate)}</div>
      </div>
      <div class="cmd-card-foot">
        <button type="button" class="cmd-action-btn primary" data-open-cmd="${cmd.id}">
          ${cmd.simulatorType ? 'Try Live Reply' : 'View Guide'}
        </button>
        <button type="button" class="cmd-action-btn ghost" data-copy="${escapeHtml(cmd.syntax)}" title="${escapeHtml(aliasText)}">
          Copy
        </button>
      </div>
    </article>
  `;
}

function renderEmojiTile(item) {
  const saved = isSaved(state.saved, 'emojis', item.id);
  const url = emojiCdnUrl(item.id, Boolean(item.a), 96);
  const tag = emojiTag(item);
  return `
    <article class="emoji-tile" data-emoji-id="${item.id}">
      <div class="emoji-top">
        <button type="button" class="emoji-open-zone" data-open-emoji="${item.id}" aria-label="Preview official emoji ${escapeHtml(item.label)}">
          <div class="emoji-img-box">
            <img
              src="${url}"
              alt="${escapeHtml(item.label)}"
              class="official-emoji-img"
              width="48"
              height="48"
              loading="lazy"
              referrerpolicy="no-referrer"
              data-fallback-label="${escapeHtml(item.name)}"
            />
          </div>
          <span class="emoji-name">${escapeHtml(item.label)}</span>
          <span class="emoji-code">${item.a ? 'GIF · ' : 'PNG · '}${escapeHtml(tag)}</span>
        </button>
        <button
          type="button"
          class="save-toggle ${saved ? 'is-saved' : ''}"
          data-save-bucket="emojis"
          data-save-id="${item.id}"
          aria-pressed="${saved}"
          aria-label="${saved ? 'Remove' : 'Save'} ${escapeHtml(item.label)} emoji"
        >
          ${bookmarkIconSvg()}
        </button>
      </div>
      <span class="emoji-meta">${escapeHtml(item.meta)}</span>
    </article>
  `;
}

function renderMediaCard(item) {
  const saved = isSaved(state.saved, 'media', item.id);
  const isTransparent = item.image.endsWith('.png');
  const isGif = item.kind === 'gif';
  return `
    <article class="sticker-card">
      <button type="button" class="sticker-open" data-open-media="${item.id}" aria-label="Preview and download ${escapeHtml(item.name)}">
        <div class="sticker-media ${isGif ? 'is-gif-stage' : ''} ${isTransparent ? 'is-checker' : ''}">
          <img
            src="${escapeHtml(item.image)}"
            alt="${escapeHtml(item.name)}"
            class="${isGif ? 'media-gif-img' : 'media-meme-img'}"
            loading="lazy"
            referrerpolicy="no-referrer"
          />
        </div>
      </button>
      <div class="sticker-row">
        <div class="sticker-text">
          <div class="sticker-name">${escapeHtml(item.name)}</div>
          <div class="sticker-meta">${escapeHtml(item.tag)} · ${escapeHtml(item.caption)}</div>
        </div>
        <button
          type="button"
          class="save-toggle ${saved ? 'is-saved' : ''}"
          data-save-bucket="media"
          data-save-id="${item.id}"
          aria-pressed="${saved}"
          aria-label="${saved ? 'Remove' : 'Save'} ${escapeHtml(item.name)}"
        >
          ${bookmarkIconSvg()}
        </button>
      </div>
    </article>
  `;
}

function renderEmpty(title, text) {
  return `
    <div class="empty-state">
      <h2 class="empty-state-title">${escapeHtml(title)}</h2>
      <p class="empty-state-text">${escapeHtml(text)}</p>
    </div>
  `;
}

function wireImageFallbacks(container) {
  container.querySelectorAll('img.official-emoji-img, img.media-gif-img, img.inline-discord-emoji').forEach((img) => {
    if (img.dataset.errWired) return;
    img.dataset.errWired = '1';
    img.addEventListener('error', () => {
      img.classList.add('is-broken');
      const fallback = document.createElement('span');
      fallback.className = img.classList.contains('inline-discord-emoji') ? 'inline-emoji-fallback' : 'emoji-fallback';
      fallback.textContent = img.getAttribute('alt') || ':owo:';
      if (img.parentElement) {
        img.replaceWith(fallback);
      }
    });
  });
}

function renderActiveView() {
  document.querySelectorAll('.view-panel').forEach((panel) => {
    panel.hidden = panel.id !== `view-${state.tab}`;
  });

  document.querySelectorAll('[data-tab]').forEach((btn) => {
    const active = btn.dataset.tab === state.tab;
    btn.classList.toggle('is-active', active);
    if (active) {
      btn.setAttribute('aria-current', 'page');
    } else {
      btn.removeAttribute('aria-current');
    }
  });

  if (state.tab === 'commands') {
    const items = filterCommands(COMMANDS, { category: state.commandCategory, query: state.query });
    els.commandCountText.textContent = `Showing ${items.length} of ${COMMANDS.length} commands`;
    els.commandsGrid.innerHTML = items.length
      ? items.map(renderCommandCard).join('')
      : renderEmpty('No commands found', 'Try searching another word like hunt, slots, pray, or hug.');
    wireImageFallbacks(els.commandsGrid);
  } else if (state.tab === 'emojis') {
    if (!state.emojisLoaded) {
      els.emojiCountText.textContent = state.emojisError
        ? 'Could not load official emojis dataset'
        : 'Loading 1,349 official OwO Bot emojis...';
      els.emojiLoadMoreWrap.hidden = true;
      if (state.emojisError) {
        els.emojisGrid.innerHTML = renderEmpty('Dataset unavailable', 'Refresh the page to reload official-emojis.json.');
      }
      return;
    }
    const items = filterEmojis(state.officialEmojis, { group: state.emojiGroup, query: state.query });
    const slice = items.slice(0, state.emojiLimit);
    els.emojiCountText.textContent = `Showing ${slice.length} of ${items.length.toLocaleString('en-US')} official emojis`;
    els.emojisGrid.innerHTML = slice.length
      ? slice.map(renderEmojiTile).join('')
      : renderEmpty('No official emojis found', 'Try searching cowoncy, gem, ring, box, slot, cry, or sword.');
    wireImageFallbacks(els.emojisGrid);

    const remaining = items.length - slice.length;
    if (remaining > 0) {
      els.emojiLoadMoreWrap.hidden = false;
      els.emojiLoadMoreBtn.textContent = `Load ${Math.min(EMOJI_PAGE_SIZE, remaining)} more emojis (${remaining} remaining)`;
    } else {
      els.emojiLoadMoreWrap.hidden = true;
    }
  } else if (state.tab === 'media') {
    const allMedia = buildOfficialMediaList();
    const items = filterMedia(allMedia, { kind: state.mediaKind, query: state.query });
    els.mediaCountText.textContent = `Showing ${items.length} of ${allMedia.length} official GIFs & meme templates`;
    els.mediaGrid.innerHTML = items.length
      ? items.map(renderMediaCard).join('')
      : renderEmpty('No official media found', 'Try clearing your search or switching between GIFs and Memes.');
    wireImageFallbacks(els.mediaGrid);
  } else if (state.tab === 'botkit') {
    // Static download hub for Python Discord Bot ZIP, Logo, and Banner
    return;
  } else if (state.tab === 'saved') {
    renderSavedView();
  }
}

function renderSavedView() {
  const total = countSaved(state.saved);
  els.savedSummaryText.textContent = `${total} saved item${total === 1 ? '' : 's'}`;
  els.clearSavedBtn.hidden = total === 0;

  if (total === 0) {
    els.savedContainer.innerHTML = renderEmpty(
      'Nothing saved yet',
      'Tap the bookmark icon on any command, official emoji, GIF, or meme template to keep it here.'
    );
    return;
  }

  const savedCmds = COMMANDS.filter((c) => state.saved.commands.includes(c.id));
  const savedEmojis = state.officialEmojis.filter((e) => state.saved.emojis.includes(e.id));
  const allMedia = buildOfficialMediaList();
  const savedMedia = allMedia.filter((m) => state.saved.media.includes(m.id));

  let html = '';
  if (savedCmds.length) {
    html += `<section class="saved-section"><h2 class="saved-section-title">Commands (${savedCmds.length})</h2><div class="commands-grid">${savedCmds.map(renderCommandCard).join('')}</div></section>`;
  }
  if (savedEmojis.length) {
    html += `<section class="saved-section"><h2 class="saved-section-title">Official Emojis (${savedEmojis.length})</h2><div class="emojis-grid">${savedEmojis.map(renderEmojiTile).join('')}</div></section>`;
  }
  if (savedMedia.length) {
    html += `<section class="saved-section"><h2 class="saved-section-title">GIFs & Memes (${savedMedia.length})</h2><div class="stickers-grid">${savedMedia.map(renderMediaCard).join('')}</div></section>`;
  }
  els.savedContainer.innerHTML = html;
  wireImageFallbacks(els.savedContainer);
}

function openCommandModal(id) {
  const cmd = COMMANDS.find((c) => c.id === id);
  if (!cmd) return;
  state.activeCommandId = id;
  els.cmdDialogCategory.textContent = cmd.category;
  els.cmdDialogTitle.textContent = cmd.syntax;

  const aliases = cmd.aliases.length ? cmd.aliases.join(', ') : 'None';
  const inputNeeded = cmd.simulatorType === 'owoify' || cmd.simulatorType === 'choose';
  const inputLabel = cmd.simulatorType === 'owoify' ? 'Type text to owoify:' : 'Options separated by | :';
  const inputPlaceholder = cmd.simulatorType === 'owoify' ? 'Hello friend, let us hunt dragons!' : 'Hunt | Slots | Battle | Daily';

  els.cmdDialogBody.innerHTML = `
    <p class="dialog-prose">${escapeHtml(cmd.summary)}</p>
    <div class="dialog-specs">
      <div class="spec-box"><span class="spec-label">Aliases</span><span class="spec-value">${escapeHtml(aliases)}</span></div>
      <div class="spec-box"><span class="spec-label">Cooldown</span><span class="spec-value">${escapeHtml(cmd.cooldown)}</span></div>
      <div class="spec-box"><span class="spec-label">Cost</span><span class="spec-value">${escapeHtml(cmd.cost)}</span></div>
      <div class="spec-box"><span class="spec-label">Command Name</span><span class="spec-value">${escapeHtml(cmd.name)}</span></div>
    </div>
    ${inputNeeded ? `<div class="sim-input-row"><label for="simCustomInput">${inputLabel}</label><input id="simCustomInput" type="text" placeholder="${inputPlaceholder}" /></div>` : ''}
    <div class="sim-box">
      <div class="sim-bot-row">
        <img src="/assets/official/owobot-icon.png" alt="OwO Bot" class="sim-avatar" width="24" height="24" />
        <span class="sim-bot-name">OwO</span>
        <span class="sim-bot-sub">APP · Official reply format</span>
      </div>
      <div class="sim-reply-text" id="simReplyOutput">${formatDiscordLite(cmd.replyTemplate)}</div>
    </div>
    <div class="dialog-actions">
      ${cmd.simulatorType ? `<button type="button" class="btn-primary" id="runSimBtn">Try Live Reply</button>` : ''}
      <button type="button" class="btn-secondary" id="copyCmdModalBtn">Copy Command</button>
    </div>
    <p class="dialog-tip"><strong>Tip:</strong> ${formatDiscordLite(cmd.tips)}</p>
  `;
  wireImageFallbacks(els.cmdDialogBody);

  const simBtn = document.getElementById('runSimBtn');
  if (simBtn) {
    simBtn.addEventListener('click', () => {
      const inputEl = document.getElementById('simCustomInput');
      const outputEl = document.getElementById('simReplyOutput');
      const nextReply = simulateReply(cmd, Math.random, inputEl ? inputEl.value : '');
      outputEl.innerHTML = formatDiscordLite(nextReply);
      wireImageFallbacks(outputEl);
    });
  }

  document.getElementById('copyCmdModalBtn').addEventListener('click', () => {
    copyText(cmd.syntax, 'Command copied');
  });

  els.commandDialog.showModal();
}

function openEmojiModal(id) {
  const item = state.officialEmojis.find((e) => e.id === id);
  if (!item) return;
  const tag = emojiTag(item);
  const previewUrl = emojiCdnUrl(item.id, Boolean(item.a), 256);
  const downloadUrl = emojiCdnUrl(item.id, Boolean(item.a), 512);
  const ext = item.a ? 'gif' : 'png';

  els.assetDialogTag.textContent = `Official ${item.a ? 'Animated GIF' : 'Static PNG'} · ${item.g}`;
  els.assetDialogTitle.textContent = item.label;

  els.assetDialogBody.innerHTML = `
    <div class="sticker-preview-stage is-emoji-stage">
      <img src="${previewUrl}" alt="${escapeHtml(item.label)}" referrerpolicy="no-referrer" />
    </div>
    <div class="dialog-specs">
      <div class="spec-box spec-wide"><span class="spec-label">Discord Tag</span><span class="spec-value">${escapeHtml(tag)}</span></div>
      <div class="spec-box"><span class="spec-label">Emoji ID</span><span class="spec-value">${escapeHtml(item.id)}</span></div>
      <div class="spec-box"><span class="spec-label">Format</span><span class="spec-value">${item.a ? 'Animated GIF' : 'Lossless PNG'}</span></div>
      <div class="spec-box spec-wide"><span class="spec-label">Shortcode</span><span class="spec-value">:${escapeHtml(item.name)}:</span></div>
    </div>
    <p class="dialog-prose">${escapeHtml(item.meta)}</p>
    <div class="dialog-actions">
      <button type="button" class="btn-primary" id="downloadEmojiBtn">Download ${ext.toUpperCase()}</button>
      <button type="button" class="btn-secondary" id="copyEmojiTagBtn">Copy Tag</button>
      <button type="button" class="btn-secondary" id="copyEmojiUrlBtn">Copy CDN URL</button>
    </div>
    <p class="dialog-tip"><strong>Source:</strong> Real Discord CDN emoji from official <code>ChristopherBThai/Discord-OwO-Bot</code>.</p>
  `;

  document.getElementById('downloadEmojiBtn').addEventListener('click', () => {
    downloadFile(downloadUrl, `owo-${item.name}.${ext}`);
  });
  document.getElementById('copyEmojiTagBtn').addEventListener('click', () => {
    copyText(tag, 'Tag copied');
  });
  document.getElementById('copyEmojiUrlBtn').addEventListener('click', () => {
    copyText(downloadUrl, 'URL copied');
  });

  els.assetDialog.showModal();
}

function openMediaModal(id) {
  const item = buildOfficialMediaList().find((m) => m.id === id);
  if (!item) return;

  if (item.kind === 'gif' && item.emojiId) {
    openEmojiModal(item.emojiId);
    return;
  }

  const ext = item.image.split('.').pop() || 'png';
  const isTransparent = ext === 'png';
  els.assetDialogTag.textContent = `Official ${item.tag}`;
  els.assetDialogTitle.textContent = item.name;

  els.assetDialogBody.innerHTML = `
    <div class="sticker-preview-stage ${isTransparent ? 'is-checker' : ''}">
      <img src="${escapeHtml(item.image)}" alt="${escapeHtml(item.name)}" class="media-meme-preview" />
    </div>
    <p class="dialog-prose">${escapeHtml(item.description)}</p>
    <div class="dialog-actions">
      <button type="button" class="btn-primary" id="downloadMediaBtn">Download ${ext.toUpperCase()}</button>
      <button type="button" class="btn-secondary" id="copyMediaCmdBtn">Copy Command</button>
    </div>
    <p class="dialog-tip"><strong>Command:</strong> <code>${escapeHtml(item.command)}</code></p>
  `;

  document.getElementById('downloadMediaBtn').addEventListener('click', () => {
    downloadFile(item.image, `owo-${item.id}.${ext}`);
  });
  document.getElementById('copyMediaCmdBtn').addEventListener('click', () => {
    copyText(item.command, 'Command copied');
  });

  els.assetDialog.showModal();
}

async function loadOfficialEmojis() {
  try {
    const res = await fetch('/js/official-emojis.json');
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    const data = await res.json();
    state.officialEmojis = Array.isArray(data) ? data : [];
    state.emojisLoaded = true;
    state.emojisError = false;
    updateStatsBanner();
    if (state.tab === 'emojis' || state.tab === 'media' || state.tab === 'saved') {
      renderActiveView();
    }
  } catch {
    state.emojisError = true;
    if (state.tab === 'emojis') renderActiveView();
  }
}

// Theme Handling
function applyTheme(theme) {
  document.documentElement.setAttribute('data-theme', theme);
  const isLight = theme === 'light';
  els.themeColorMeta.setAttribute('content', isLight ? '#f6f7fa' : '#111317');
  els.themeToggle.setAttribute('aria-label', isLight ? 'Switch to dark theme' : 'Switch to light theme');
  try {
    localStorage.setItem(STORAGE_THEME_KEY, theme);
  } catch {
    // ignore
  }
}

function initTheme() {
  let savedTheme = 'dark';
  try {
    savedTheme = localStorage.getItem(STORAGE_THEME_KEY) || 'dark';
  } catch {
    savedTheme = 'dark';
  }
  applyTheme(savedTheme);
}

// PWA Install Handling
function initPwaInstall() {
  const isStandalone =
    window.matchMedia('(display-mode: standalone)').matches ||
    window.navigator.standalone === true;
  if (isStandalone) return;

  const isIOS = /iphone|ipad|ipod/i.test(window.navigator.userAgent);
  if (isIOS) {
    els.installBtn.hidden = false;
    els.installBtn.textContent = 'Install';
  }

  window.addEventListener('beforeinstallprompt', (e) => {
    e.preventDefault();
    state.deferredInstallPrompt = e;
    els.installBtn.hidden = false;
    els.installBtn.textContent = 'Install App';
  });

  window.addEventListener('appinstalled', () => {
    state.deferredInstallPrompt = null;
    els.installBtn.hidden = true;
    showToast('OwO Guide installed!');
  });

  els.installBtn.addEventListener('click', async () => {
    if (state.deferredInstallPrompt) {
      state.deferredInstallPrompt.prompt();
      const { outcome } = await state.deferredInstallPrompt.userChoice;
      if (outcome === 'accepted') {
        els.installBtn.hidden = true;
      }
      state.deferredInstallPrompt = null;
    } else if (isIOS) {
      els.iosDialog.showModal();
    }
  });
}

function initConnectivity() {
  const update = () => {
    els.offlineBanner.hidden = navigator.onLine;
  };
  update();
  window.addEventListener('online', update);
  window.addEventListener('offline', update);
}

function registerServiceWorker() {
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
      navigator.serviceWorker
        .register('/sw.js', { updateViaCache: 'none' })
        .then((reg) => {
          reg.update().catch(() => {});
        })
        .catch(() => {
          // ignore in restricted environments
        });
    });
  }
}

function bindEvents() {
  document.querySelectorAll('[data-tab]').forEach((btn) => {
    btn.addEventListener('click', () => {
      state.tab = btn.dataset.tab;
      renderActiveView();
      window.scrollTo({ top: 0, behavior: 'smooth' });
    });
  });

  document.getElementById('brandLink').addEventListener('click', (e) => {
    e.preventDefault();
    state.tab = 'commands';
    renderActiveView();
    window.scrollTo({ top: 0, behavior: 'smooth' });
  });

  els.themeToggle.addEventListener('click', () => {
    const current = document.documentElement.getAttribute('data-theme');
    applyTheme(current === 'light' ? 'dark' : 'light');
  });

  els.globalSearch.addEventListener('input', (e) => {
    state.query = e.target.value;
    state.emojiLimit = EMOJI_PAGE_SIZE;
    els.clearSearchBtn.hidden = !state.query;
    renderActiveView();
  });

  els.clearSearchBtn.addEventListener('click', () => {
    state.query = '';
    state.emojiLimit = EMOJI_PAGE_SIZE;
    els.globalSearch.value = '';
    els.clearSearchBtn.hidden = true;
    els.globalSearch.focus();
    renderActiveView();
  });

  els.commandFilters.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-category]');
    if (!btn) return;
    state.commandCategory = btn.dataset.category;
    renderFilterBars();
    renderActiveView();
  });

  els.emojiFilters.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-group]');
    if (!btn) return;
    state.emojiGroup = btn.dataset.group;
    state.emojiLimit = EMOJI_PAGE_SIZE;
    renderFilterBars();
    renderActiveView();
  });

  els.emojiLoadMoreBtn.addEventListener('click', () => {
    state.emojiLimit += EMOJI_PAGE_SIZE;
    renderActiveView();
  });

  els.mediaFilters.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-kind]');
    if (!btn) return;
    state.mediaKind = btn.dataset.kind;
    renderFilterBars();
    renderActiveView();
  });

  document.getElementById('mainContent').addEventListener('click', (e) => {
    const saveBtn = e.target.closest('[data-save-bucket]');
    if (saveBtn) {
      const bucket = saveBtn.dataset.saveBucket;
      const id = saveBtn.dataset.saveId;
      state.saved = toggleSaved(state.saved, bucket, id);
      persistSaved();
      const nowSaved = isSaved(state.saved, bucket, id);
      showToast(nowSaved ? 'Saved to bookmarks' : 'Removed from saved');
      renderActiveView();
      return;
    }

    const openCmd = e.target.closest('[data-open-cmd]');
    if (openCmd) {
      openCommandModal(openCmd.dataset.openCmd);
      return;
    }

    const openEmoji = e.target.closest('[data-open-emoji]');
    if (openEmoji) {
      openEmojiModal(openEmoji.dataset.openEmoji);
      return;
    }

    const openMedia = e.target.closest('[data-open-media]');
    if (openMedia) {
      openMediaModal(openMedia.dataset.openMedia);
      return;
    }

    const copyBtn = e.target.closest('[data-copy]');
    if (copyBtn) {
      copyText(copyBtn.dataset.copy, 'Copied');
    }
  });

  els.clearSavedBtn.addEventListener('click', () => {
    state.saved = createEmptySaved();
    persistSaved();
    renderActiveView();
    showToast('Cleared all saved items');
  });

  els.closeCmdDialog.addEventListener('click', () => els.commandDialog.close());
  els.closeAssetDialog.addEventListener('click', () => els.assetDialog.close());
  els.closeIosDialog.addEventListener('click', () => els.iosDialog.close());

  [els.commandDialog, els.assetDialog, els.iosDialog].forEach((dlg) => {
    dlg.addEventListener('click', (e) => {
      if (e.target === dlg) dlg.close();
    });
  });
}

function init() {
  registerServiceWorker();
  initTheme();
  updateStatsBanner();
  updateSavedCounts();
  renderFilterBars();
  renderActiveView();
  bindEvents();
  loadOfficialEmojis();
  initPwaInstall();
  initConnectivity();
}

init();
