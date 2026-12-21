#!/usr/bin/env bash
set -e
if [ ! -f .env ]; then
  cp .env.example .env
  echo "Created .env — please paste your DISCORD_TOKEN inside .env and re-run!"
  exit 1
fi
pip install -r requirements.txt
python3 bot.py
