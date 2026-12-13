# Sunday, december 13th 2026

## History for new cards, without guessing how many

After a quiet month, the project came back with a gap that had always been filled by hand. Cards that users add arrive without price history. Replaying all the old price files fills it in, but `bulk_update --newest N` only handles the N highest ids, so every run started with a guess at N. That is why the run was still started manually. The updater now has `--missing-only`. For each file it handles only the cards that were released before that file and have no price row in its ±5-day window, the same window that already deduplicates price rows. Replaying every file with this flag fills each gap, however old, and asks for no number at all. A throwaway Postgres confirmed it. A new card with a low id got its old price, and its current estimate was left alone. A card released after the file was skipped, and the backfilled collection value came out right to the cent. A second run wrote nothing. The verbose log now also reports how many of the handled cards don't appear in the file.

### Decision: how the run finds the new cards

- **Count the cards without any history and pass that as N**: simple, but a new card gets one price row at its first weekly import and then no longer counts, even though its past is still empty. New cards also don't have to be the highest ids.
- **Remember the highest id handled so far**: adds state that has to be kept somewhere, breaks on a failed run, and still assumes ids follow the order cards were added.
- **Let each file find its own gap** (chosen): no state and no count. A rerun is a cheap no-op, and an interrupted run is simply finished by the next one.

### Decision: cards a file doesn't contain

- **Record which cards were already checked against which file**: they would never be looked at again, but it needs a new table that would also have to be cleared if a file were ever corrected.
- **Check them again on every replay** (chosen): it costs one dictionary lookup per card and no writes. That is cheap enough to accept, and the code stays simple.

### Decision: how often to replay

- **Nightly**: new cards get their history a few days sooner. But every run parses every historical file and recomputes every week's value, and a replay of a file younger than five days would recompute its snapshot with what is owned now.
- **Weekly** (chosen): Saturdays at 1pm, an hour after the weekly price import. The colofon now tells users about it.

### Decision: files that are still recent

A file younger than five days counts as recent, and running it again recomputes its snapshot with what is owned *now*. So the replay's timing quietly depended on the import's.

- **Keep the replay close to the import**: works today, but breaks without warning if either schedule moves.
- **Skip recent files with `--missing-only`** (chosen): they are left alone until they count as backfill, a week later. Now neither schedule depends on the other.

The weekly chore no longer needs anyone to work out a number.

## In step with the other projects on the Pi

Several projects now share one Raspberry Pi, and `STANDARDS.md` writes down how they should be run, drawn from the home dashboard. This project followed only part of it. Today it got a `Makefile` that lists its own commands, and a Compose file in which the app is published on `127.0.0.1` only. The app also has a healthcheck on a new `/api/health`, a pinned image, and a restart policy. The updater got a container of its own, so the host needs Python no longer. A `db-tools` container handles psql, migrations and backups. A backup is written to `.partial` first. A restore loads into a fresh database and only then renames the old one aside, never dropping it. The README was rewritten from the Next.js template, with `docs/caddy.md` and `docs/without-docker.md` beside it. The new `ideas/` folder keeps track of what is still left. A throwaway stack proved every command. A broken dump left the database untouched and brought the app back up. Two things went less smoothly. The very first image build failed once, and an identical build right after passed; the cause is still unknown. And `.env.example` can't be written by Claude, so its lines were handed over to be pasted in.

### Decision: where the database lives

- **Into Compose now**: what the standard asks, but it is a real data migration of the live collection.
- **Stay on the host for now** (chosen): the app and tools reach it through `host.docker.internal`. The bundled database is still there for local testing in `docker-compose.db.yml`. The move is written down in `ideas/full-standards-compliance.md`, and the backup and restore commands it will need already exist.

### Decision: a password in front of the app

- **Caddy with `basic_auth`**, as the standard suggests: it would collide with the API, which sends its key in the same `Authorization` header.
- **No password** (chosen): unlike the other projects, this one is meant to be public and has its own login. `docs/caddy.md` explains why, and how to leave `/api/*` out if a password ever comes.

### Decision: one Compose file or two

- **Keep `docker-compose.prod.yml` beside a development file**: two files that already disagreed about where the database lives.
- **One `docker-compose.yml`, plus `docker-compose.db.yml` for a bundled database** (chosen): `make` always means the real setup. Compose itself picks up the local variant through `COMPOSE_FILE` in `.env`.

The older diary days also got one footer each, as the standard asks.

## The example settings lose their dot

The handed-over `.env.example` raised a question: why can't Claude write a file that holds no secrets? The answer is in the organization's settings. They deny `.env` and `.env.*` to keep real secrets out of reach, and that pattern takes the example file along with them. A local exception can't help, because a deny always wins. So the standard itself changed. The example is now called `env.example`, and Claude can read and maintain it, which is what the standard wanted all along. `STANDARDS.md` explains the unusual name, and the dashboard still has its file to rename.

### Decision: how to keep the example within reach

- **Hand over the lines, or a temporary file to rename**: it works, but Claude can never read the result back, so every change starts from memory.
- **Ask the admin to narrow the rule**: the clean fix, but slow, and it would cover only this organization.
- **Another name** (chosen): `env.example` falls outside the rule and needs no exception in `.gitignore`. `.env.sample` and `.env.template` would have been blocked too. The price is a less familiar name, and a stricter rule: never a real secret in this file, not even for a moment.

## The price scripts come home

The last pieces of the price pipeline still lived outside the project, in four scripts on the Pi. They leaned on two shared modules: one held constants, the other posted progress to a Telegram chat. They are now two commands of the updater. `download_prices` runs daily. Once the newest price file is a week old, it fetches Scryfall's cards and the dollar rate, and imports them. `replay_prices` runs on Saturdays and fills in the history of new cards. Both share one function with `bulk_update`, so no subprocess, Python path or `manage.py` location is needed any more. The download improved on the way. The old script held the whole decompressed file in memory as Python objects and then filtered it a second time. Now it streams the gzip line by line and keeps four fields as it goes: 120,287 cards in seven seconds, without the Pi needing to hold them all. Logging is now Python's own `logging`, and a small handler sends each progress message to Telegram as it happens. It was tested with the network stubbed: only progress and problems reach the chat, a chat that can't be reached never stops an import, and the bot token never appears in an error. In a throwaway stack, a real Scryfall download was imported as a snapshot with the right value. The replay then skipped today's file and filled in a new card's history from an older one.

### Decision: how to keep the Telegram messages

- **Keep the shared `moesberry_logging` module**: no change in behaviour, but it lives outside the repository and outside the container.
- **A `logging.Handler` in the updater** (chosen): every message goes through the standard logger. The console always gets it, and the chat gets it when `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` are set. Levels replace the old `quiet` and `verbose` flags. INFO is a handful of messages per run, because each one is a notification on a phone.

### Decision: scripts beside the updater, or inside it

- **Copy them into `scripts/`**: the least change, but they would still start `manage.py` as a subprocess, need their own dependencies, and keep the constants.
- **Management commands in the updater** (chosen): one image, one configuration, and a crontab of two `make` lines.

## Optional settings step aside

A small question with a tidy answer: does an empty `APP_PORT=` in `.env` still get its default? It does. Every optional setting uses `${VAR:-default}`, and the colon makes an empty value count as missing. Even so, `env.example` now comments out every optional setting, with its default as the value. After copying it, the only line left uncommented is `DATABASE_URL`, which is exactly what has to be filled in. `STANDARDS.md` got the same rule in one sentence, beside the one on required variables.

## A backup that failed now leaves nothing behind

The first backup on the Pi left a `.partial` file next to a good `.sql`. The shell creates the output file before `pg_dump` has even connected. The first attempt hit a Postgres client older than the server, which `pg_dump` refuses to work with. Make stopped before the rename, and only after `POSTGRES_TOOLS_VERSION` was raised did the second attempt succeed. The `.partial` did its job, since nobody would mistake it for a backup, but nothing useful was left in it. `make export_database` now removes it when the dump fails and says that nothing was written.

## The Caddy network finds its way back

On the Pi, the old production setup had an override file that put the app on the network of a Caddy container shared by several projects. In the new setup it simply becomes `docker-compose.override.yml`: Compose loads it by itself, and so does every `make` command. It is gitignored, because it belongs to that one machine. `docs/caddy.md` now describes this third way, with two lessons from thinking it through. Keep the `default` network beside `caddy`, or a future database in Compose would be out of reach. And give Caddy an alias to aim at, because on a shared network plain `app` could just as well be another project's service. This also settles an earlier worry: Caddy reaches the app over the network, so the move to `127.0.0.1` never put the public site at risk.

## Proof that the cron job ran

Everything works on the Pi, apart from two things that can't be seen yet: the cron jobs and Telegram. Both can be tried today. A one-line `shell -c` sends a test message through the same configuration as a real run. A replay started with `env -i` and a bare `PATH` comes close to what cron sees. But the daily download stayed silent on days with nothing to do, so `cron.log` couldn't tell whether it had run at all. It now writes one line, "Nothing to do", to the console and the log. A message marked `extra={'telegram': False}` is skipped by the Telegram handler, so the phone stays quiet.

---

Author: Lucas Moeskops <lucasmoeskops@gmail.com>
Co-author: Claude Opus 5.5 <noreply@anthropic.com>
