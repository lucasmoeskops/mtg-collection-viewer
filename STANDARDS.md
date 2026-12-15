# Project standards

Nov 21, 2026, updated Dec 15, 2026 · Lucas Moeskops

Habits that worked well in the home dashboard (`~/Projects/dashboard`), written down so other projects can start with them. Each says what it is, why, and where the dashboard shows it. They suit small self-hosted projects built with Claude Code; take what fits. Since December, Claude and I plan and hand over work through the workstation (`~/Projects/workstation`), so section 6 says how a project joins it and what moves there from the repository.

## 1. A diary

A folder `diary/` that tells how the project came to be, as a researcher's notebook: what was done on each working day, what went better or worse than expected, and each decision with the options considered and the one chosen, and why.

- **Layout:** `diary/2026-november/21-saturday.md`, a folder per month and a file per day, so the days sort by name within a month. The file opens with `# Saturday, November 21st 2026`; each entry is a `## ` heading of at most 80 characters, and each decision a `### Decision: …` with *Considered* and *Chosen*.
- **One author footer per day,** at the very end: name, e-mail, and Claude as co-author when it helped. A later entry the same day goes before the footer.
- **Written with the `diary-entry` skill** (`~/.claude/skills/`), after each meaningful step, in the same commit as the work.
- **Why:** git says what changed; the diary says why, and what was tried and dropped. The workstation holds what is still open; the diary keeps the story of what was done, so it stays in the repository. It brings a new session (or a person) up to speed in minutes, and keeps rejected ideas from coming back unexamined.
- **Example:** `diary/` in the dashboard.

## 2. A Makefile

A `Makefile` with the commands you need day to day, so nobody has to remember Compose's flags.

- **`make` alone lists the commands,** from a `## ` comment after each target:

  ```make
  .DEFAULT_GOAL := help
  help: ## List the commands
  	@grep -E '^[a-z_]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-16s %s\n", $$1, $$2}'
  ```

- **The usual ones:** `start`, `stop`, `logs` (with `SERVICE=…`), `rebuild` (build with the newest base images and restart what changed), `update` (`git pull`, then rebuild). Then the project's own: `migrate`, `psql`, `export_database` and `import_database` for backups.
- **Safe by default:** a backup is written to a `.partial` file first and renamed once it is complete; a restore keeps the old database aside instead of dropping it.
- **Example:** `Makefile` in the dashboard.

## 3. Docker Compose, ready for Caddy

Everything runs with `docker compose up -d`; nothing needs installing on the host but Docker.

- **Localhost only.** Every published port binds `127.0.0.1` (`"127.0.0.1:${APP_PORT:-3000}:3000"`), even on a home network or a shared Tailscale network. The only way in from another device is Caddy, with a password.
- **Caddy, on the host or in Compose.** `docs/caddy.md` shows both: a Caddyfile with `basic_auth` and `reverse_proxy`, and a `docker-compose.override.yml` that adds Caddy and takes the app's port away (`ports: !reset []`). Caddy gets HTTPS for a `*.ts.net` name from Tailscale by itself. When the app needs to know who is looking, Caddy passes the logged-in name in a header (`header_up X-Dashboard-User {http.auth.user.id}`), which it overwrites so nobody can pose as someone else.
- **Healthchecks and order.** Each service has a healthcheck, and `depends_on` with `condition: service_healthy` or `service_completed_successfully`, so migrations run before the app starts.
- **Pinned versions** of images (`timescale/timescaledb:2.30.2-pg17`), raised on purpose, and `restart: unless-stopped`.
- **Example:** `docker-compose.yml` and `docs/caddy.md` in the dashboard.

## 4. A README for setting up with Docker

A `README.md` that gets someone from a fresh clone to a running app, without reading the code.

- **What it is,** in two sentences, and its parts in a small table (part, what it does, folder).
- **Getting started,** numbered: 1. settings (`cp env.example .env`, and what to fill in), 2. start (`make start`, and where to open it), 3. anything that runs once, such as loading history.
- **Day to day:** the `make` commands, updating, backups, and a link to `docs/caddy.md` for opening it to other devices.
- **Tests,** and how to run them against the database in Compose.
- **Repository layout.**
- Running without Docker, when possible, goes in its own file (`docs/without-docker.md`), so the README stays about the common way.
- **Example:** `README.md` in the dashboard.

## 5. An `.env` file

All settings and secrets in one `.env` beside `docker-compose.yml`, which Compose reads by itself.

- **`.env` is gitignored; `env.example` is committed,** with every variable, a comment on what it does, and safe or empty values. A new setting goes into `env.example` in the same commit as the code that reads it. Never a real secret, not even temporarily: Claude can read this file.
- **Compose says what is missing.** A required variable is `${POSTGRES_PASSWORD:?set POSTGRES_PASSWORD in .env}`, so a forgotten one stops `up` with that message; an optional one is `${APP_PORT:-3000}` (with the colon, so an empty value gets the default too). In `env.example`, a required setting is a plain line to fill in, and an optional one is commented out with its default as the value (`# APP_PORT=3000`). After copying, the lines without `#` are exactly what has to be filled in.
- **Each service gets only its own variables,** listed in `environment:`, rather than the whole file through `env_file`.
- **Why `env.example` and not the usual `.env.example`:** Claude Code cannot read `.env` or `.env.*` files (a deliberate block in the organization's settings, which also stops it from editing them). Without the leading dot, the example stays outside that block, so Claude can learn from it what exists and keep it up to date itself. You still fill in the values in `.env`.
- **Example:** `env.example` in the MTG collection viewer (`~/Projects/mtg-card-viewer`); the dashboard still has a `.env.example` to rename.

## 6. The workstation

The workstation is where Claude and I work on a project asynchronously. I use its website; Claude uses its MCP server. It holds what is still open: ideas being refined, tasks for either of us, requests from me that Claude turns into its own tasks, comments, and screenshots or notes on an idea. Between sessions, its inboxes tell each of us what the other did.

- **Connecting a project:**
  1. Create the project on the website, and a key on its Keys page.
  2. Commit an `.mcp.json` that sends the key from the environment (`"Authorization": "Bearer ${WORKSTATION_KEY}"`), never the key itself.
  3. Put `export WORKSTATION_KEY=…` in an `.envrc` (direnv), gitignored.
  4. Add one line to `CLAUDE.md`: *At the start of a session, call `get_project`, `get_updates` and `next_task` on the workstation (see the `workstation` skill).*

  The workstation's README has the details.
- **The `workstation` skill** (`~/.claude/skills/`, linked from the workstation's repository with `make install_skill`) holds the way of working:
  - starting a session from the inbox;
  - turning requests into tasks;
  - writing a task's result before completing it;
  - locking an idea to edit it;
  - sending the commit with every change.

  A project's `CLAUDE.md` adds only what is particular to it.
- **What moves there:**
  - The roadmap becomes the project's board.
  - `ideas/` becomes the project's ideas. A rejected idea is completed by both of us, with the reasons in a comment, instead of moving to `ideas/rejected/`.
  - A review becomes a task that blocks the step it guards.
- **What stays in the repository:**
  - the code;
  - `docs/`, the design as it is now, with its status line;
  - the diary;
  - `CLAUDE.md`, the README and the changelog.

  A task's result says what was built and points at the commit. It doesn't repeat the design doc or the diary.
- **Why:** files in the repository only change when someone is working in it. On the workstation I can leave a request, answer a question or move a task while no session is open, and Claude picks it up at the start of the next one, with a list of what happened in between.

## Worth considering too

Habits from the dashboard that go beyond setup, for projects that grow:

- **`CLAUDE.md`** saying what to read at the start of a session (the workstation first, then the design and the latest diary entries) and which rules are easy to break (which databases may be changed, which never).
- **`docs/architecture.md`** (or `docs/design.md`) with a status line at the top, kept in sync with the code. The ordered roadmap that used to follow it is now the project's board on the workstation (section 6); a step becomes a ready task only once it is designed.
- **A changelog for the people who use it,** in plain words, one version per day (`## 2026.11.21`).
- **A review task** always on the board, blocking the step where a mistake would cost most: tests as a baseline, the riskiest code read end to end by Claude and by a second reviewer who gets only the code and the design, the docs held against the code. Weak spots that are accepted rather than fixed go into one idea that is kept up to date, so they stay in view.
- **`sources/`**, gitignored, for reference material such as captures and exports, which may hold personal data.
- **Commits with the `fancy-commit` skill:** rhyming, at most 55 characters per line.
