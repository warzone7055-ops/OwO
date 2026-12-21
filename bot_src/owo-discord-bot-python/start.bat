@echo off
if not exist .env (
  copy .env.example .env
  echo Created .env — please paste your DISCORD_TOKEN inside .env and re-run!
  pause
  exit /b 1
)
pip install -r requirements.txt
python bot.py
pause
