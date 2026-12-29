# Apple Fortune AI Telegram Bot

## Files
- `main.py`: Telegram bot commands.
- `requirements.txt`: Python dependencies.
- `.github/workflows/bot.yml`: GitHub Actions workflow.

## Commands
- `/start`
- `/guess` — random visual guesses.
- `/ai` — frequency analysis of manually recorded past rounds.
- `/result 1 2 3 4 5 1 2 3 4 5` — record the observed safe column for each of 10 rows.
- `/stats`
- `/search Apple of Fortune`

## Important
The AI feature is frequency analysis of past entered data. It cannot reveal hidden game outcomes and does not guarantee future safe cells. Only enter results you actually observed. GitHub Actions is not reliable permanent hosting for a continuously polling Telegram bot; a persistent Python host is preferable.
