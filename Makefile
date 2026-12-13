.DEFAULT_GOAL := help

COMPOSE := docker compose
TOOLS := $(COMPOSE) run --rm -T db-tools
STAMP := $(shell date +%Y-%m-%d_%H%M%S)

help: ## List the commands
	@grep -E '^[a-z_]+:.*## ' $(MAKEFILE_LIST) | awk -F':.*## ' '{printf "  make %-16s %s\n", $$1, $$2}'

start: ## Start the app in the background
	$(COMPOSE) up -d

stop: ## Stop the app
	$(COMPOSE) down

logs: ## Follow the logs (SERVICE=app for one service)
	$(COMPOSE) logs -f --tail=100 $(SERVICE)

rebuild: ## Build with the newest base images and restart what changed
	$(COMPOSE) --profile tools build --pull
	$(COMPOSE) up -d

update: ## git pull, then rebuild
	git pull --ff-only
	$(MAKE) rebuild

migrate: ## Apply a migration by hand: make migrate FILE=migrations/<name>.sql
	@test -n "$(FILE)" || { echo "Usage: make migrate FILE=migrations/<name>.sql"; exit 1; }
	$(TOOLS) sh -c 'psql -v ON_ERROR_STOP=1 "$$DATABASE_URL"' < $(FILE)

psql: ## Open a psql prompt on the database
	$(COMPOSE) run --rm db-tools sh -c 'psql "$$DATABASE_URL"'

export_database: ## Back up the database to backups/
	@mkdir -p backups
	$(TOOLS) sh -c 'pg_dump --no-owner --no-privileges "$$DATABASE_URL"' > backups/mtg-$(STAMP).sql.partial \
		|| { rm -f backups/mtg-$(STAMP).sql.partial; echo "Backup failed, nothing written"; exit 1; }
	mv backups/mtg-$(STAMP).sql.partial backups/mtg-$(STAMP).sql
	@echo "Written backups/mtg-$(STAMP).sql"

import_database: ## Restore a backup, keeping the old database aside: make import_database FILE=backups/<name>.sql
	@test -f "$(FILE)" || { echo "Usage: make import_database FILE=backups/<name>.sql"; exit 1; }
	$(COMPOSE) stop app
	$(TOOLS) sh /scripts/import-database.sh < $(FILE) || { $(COMPOSE) start app; exit 1; }
	$(COMPOSE) start app

download_prices: ## Download and import new prices once the newest file is a week old (daily cron)
	$(COMPOSE) run --rm -T updater download_prices $(ARGS)

replay_prices: ## Fill in the price history of newly added cards from all older files (weekly cron)
	$(COMPOSE) run --rm -T updater replay_prices $(ARGS)

bulk_update: ## Import a price file: make bulk_update ARGS="/prices/<file> <dollar_per_euro> <date> [--missing-only]"
	$(COMPOSE) run --rm -T updater bulk_update $(ARGS)

.PHONY: help start stop logs rebuild update migrate psql export_database import_database download_prices replay_prices bulk_update
