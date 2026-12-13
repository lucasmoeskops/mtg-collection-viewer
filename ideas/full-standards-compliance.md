# Fully compliant with the project standards

`STANDARDS.md` describes how the projects on the Raspberry Pi are set up. On 2026-12-13 this project got a Makefile, Compose for
the app, the updater and the database tools, `.env.example`, a README and `docs/caddy.md`. What is still left:

- **The database in Compose.** Postgres still runs on the host, and the app reaches it through `host.docker.internal`. Moving it
  means: `make export_database`, start the bundled database (`docker-compose.db.yml` already exists for local testing),
  `make import_database`, check, and switch `DATABASE_URL`. A real migration, to be done together and with a fresh backup.
- **The price scripts in the repository.** The daily job that downloads a new price file and the Saturday replay with
  `--missing-only` still live outside this project. They should move to `scripts/` with `make` targets, so the host crontab only
  holds `cd … && make …`.
- **A schema to start from.** A new database can only be filled from a backup; a `pg_dump --schema-only` as a starting point
  would make a fresh clone runnable on its own.
- **Tests,** and a review step on the roadmap.
- **`docs/architecture.md`** with a status line and roadmap, if the project keeps growing.
- **Clean-up:** the stale `CHANGELOG.md` (the colofon is the changelog for users), the `supabase/` folder and the
  `update-types` script left over from Supabase, and the empty `media_export/`.
- **Diary decisions** with _Considered_ and _Chosen_, if the `diary-entry` skill is changed to write them that way.
