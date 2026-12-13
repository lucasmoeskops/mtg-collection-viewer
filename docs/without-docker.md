# Running without Docker

For development. You need Node.js (see `.node-version`), Python 3.13 for the updater, and a reachable Postgres.

## App

Next.js reads `.env.local` before `.env`. The `DATABASE_URL` in `.env` names `host.docker.internal`, which only resolves inside
a container, so put one for your own machine in `.env.local`:

```
DATABASE_URL=postgresql://user:password@localhost:5432/mtg
```

Then:

```bash
npm install
npm run dev     # http://localhost:3000, with Turbopack
npm run lint
npm run fix     # Prettier and ESLint auto-fix
```

## Updater

```bash
cd updater
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
export DATABASE_URL=postgresql://… PRICES_DIR=/path/to/price/files
.venv/bin/python manage.py download_prices
.venv/bin/python manage.py replay_prices
.venv/bin/python manage.py bulk_update <file> <dollar_per_euro> <date> [--missing-only]
```

Without `DATABASE_URL`, the updater uses the `mtg` entry from your pg service file. Set `TELEGRAM_BOT_TOKEN` and
`TELEGRAM_CHAT_ID` to follow along in Telegram.
