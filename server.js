import express from 'express';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const app = express();
const PORT = Number(process.env.PORT) || 3000;
const PUBLIC_DIR = path.join(__dirname, 'public');

app.use(express.json());

// Serve web app manifest with standard MIME type for Chrome Android PWA installability
app.get('/manifest.webmanifest', (_req, res) => {
  res.setHeader('Content-Type', 'application/manifest+json; charset=utf-8');
  res.sendFile(path.join(PUBLIC_DIR, 'manifest.webmanifest'));
});

// Service worker must never be long-cached by browsers
app.get('/sw.js', (_req, res) => {
  res.setHeader('Content-Type', 'application/javascript; charset=utf-8');
  res.setHeader('Cache-Control', 'no-cache, no-store, must-revalidate');
  res.sendFile(path.join(PUBLIC_DIR, 'sw.js'));
});

// Serve static HTML, CSS, Vanilla JS, official assets, icons, and manifest
app.use(
  express.static(PUBLIC_DIR, {
    etag: true,
    maxAge: '1h',
    setHeaders(res, filePath) {
      if (filePath.endsWith('.html') || filePath.endsWith('.js') || filePath.endsWith('.css') || filePath.endsWith('.json')) {
        res.setHeader('Cache-Control', 'no-cache');
      }
    },
  })
);

// Direct attachment downloads for the Python OwO Bot clone ZIP, Logo, and Banner
const DOWNLOADS_DIR = path.join(PUBLIC_DIR, 'downloads');

app.get('/download/bot-zip', (_req, res) => {
  res.download(path.join(DOWNLOADS_DIR, 'owo-discord-bot-python.zip'), 'owo-discord-bot-python.zip');
});

app.get('/download/logo', (_req, res) => {
  res.download(path.join(DOWNLOADS_DIR, 'owo-bot-logo.png'), 'owo-bot-logo.png');
});

app.get('/download/banner', (_req, res) => {
  res.download(path.join(DOWNLOADS_DIR, 'owo-bot-banner.png'), 'owo-bot-banner.png');
});

app.get('/download/banner-gif', (_req, res) => {
  res.download(path.join(DOWNLOADS_DIR, 'owo-bot-banner.gif'), 'owo-bot-banner.gif');
});

app.get('/download/splash', (_req, res) => {
  res.download(path.join(DOWNLOADS_DIR, 'owo-bot-splash.png'), 'owo-bot-splash.png');
});

// Lightweight API health endpoint
app.get('/api/health', (_req, res) => {
  res.json({
    ok: true,
    app: 'OwO Bot Guide',
    version: '2.0.0',
  });
});

// Return HTML entry for non-API navigation routes (SPA-friendly)
app.get('*', (req, res) => {
  if (req.path.startsWith('/api/')) {
    res.status(404).json({ error: 'Not found' });
    return;
  }
  res.sendFile(path.join(PUBLIC_DIR, 'index.html'));
});

app.listen(PORT, '0.0.0.0', () => {
  console.log(`OwO Bot Guide PWA running on http://0.0.0.0:${PORT}`);
});
