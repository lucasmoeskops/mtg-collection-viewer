# MTG Collection Viewer

A web app to keep track of a personal Magic: The Gathering collection: browse and edit your cards, build Commander decks, and follow
the value of your collection over time. Prices are imported weekly from Scryfall price files by a small updater.

| Part       | What it does                                                        | Folder        |
| ---------- | ------------------------------------------------------------------- | ------------- |
| App        | Next.js web app and HTTP API ([docs/API.md](docs/API.md))           | `src/`        |
| Updater    | Imports price files and computes collection values (Python, Django) | `updater/`    |
| Migrations | SQL schema changes, applied by hand                                 | `migrations/` |
| Database   | PostgreSQL, on the host by default; bundled for local testing       | —             |

## Getting started

1. **Settings.** `cp .env.example .env` and fill in `DATABASE_URL`. For the Postgres on the host, use `host.docker.internal` as its
   host. To try the app with a database of its own instead, uncomment the lines at the bottom of `.env.example`.
2. **Start.** `make start`, then open [http://localhost:3000](http://localhost:3000) (or the `APP_PORT` you chose).
3. **Once, for a new database:** load a backup with `make import_database FILE=backups/<file>.sql`. There's no schema of its own
   in the repository yet; `migrations/` only holds changes on top of it.

## Day to day

Run `make` to see every command.

| Command                          | What it does                                                         |
| -------------------------------- | -------------------------------------------------------------------- |
| `make start` / `make stop`       | Start or stop the app                                                |
| `make logs SERVICE=app`          | Follow the logs                                                      |
| `make update`                    | `git pull`, then rebuild with the newest base images                 |
| `make migrate FILE=migrations/…` | Apply a migration                                                    |
| `make psql`                      | A psql prompt on the database                                        |
| `make export_database`           | Back up to `backups/` (written to `.partial` first, then renamed)    |
| `make import_database FILE=…`    | Restore a backup; the old database is kept as `<name>_before_<date>` |
| `make bulk_update ARGS="…"`      | Import a price file from `PRICES_DIR` (seen as `/prices`)            |

**Prices.** The weekly import and the replay that fills in history for newly added cards both use the updater:

```bash
make bulk_update ARGS="/prices/<file>.json <dollar_per_euro> <date>"                 # the weekly import
make bulk_update ARGS="/prices/<file>.json <dollar_per_euro> <date> --missing-only"  # replay an old file
```

**Opening it to other devices:** see [docs/caddy.md](docs/caddy.md). The app is only published on `127.0.0.1`.

## Tests

There are no automated tests yet. `npm run lint` checks the code style.

## Repository layout

```
src/           the Next.js app (see CLAUDE.md for its architecture)
updater/       the price updater, with its own Dockerfile
migrations/    SQL schema changes
scripts/       helper scripts used by the Makefile
docs/          API specification, Caddy, running without Docker
diary/         how the project came to be, one file per working day
ideas/         ideas not built yet
backups/       database backups (gitignored)
sources/       reference material such as price files (gitignored)
```

Running without Docker: [docs/without-docker.md](docs/without-docker.md).
