# Core Banking Lab — root Makefile
# Thin wrappers: all logic lives in infra/scripts/*.sh so it is testable
# without GNU make installed (Windows learners often lack it).
SHELL := /usr/bin/env bash
.SHELLFLAGS := -eu -o pipefail -c

SCRIPTS := infra/scripts
COMPOSE_FILE := core/fineract/docker-compose.yml

.DEFAULT_GOAL := help

.PHONY: help core-up core-down core-reset core-logs core-test core-flow core-journal

help: ## Show available targets
	@echo "Core Banking Lab — Apache Fineract local stack"
	@echo
	@echo "  make core-up       start Postgres + Fineract, wait until healthy"
	@echo "  make core-down     stop the stack (keeps data volume)"
	@echo "  make core-reset    stop and DELETE all data (fresh initdb next time)"
	@echo "  make core-logs     follow Fineract logs"
	@echo "  make core-test     health gate: auth enforced + GET /offices returns 200"
	@echo "  make core-flow     run the full business flow and assert the ledger balances"
	@echo "  make core-journal  print the journal entries created by core-flow"

core-up: ## Start the stack and wait for health
	@bash $(SCRIPTS)/core-up.sh

core-down: ## Stop the stack
	@bash $(SCRIPTS)/core-down.sh

core-reset: ## Stop the stack and wipe the data volume
	@bash $(SCRIPTS)/core-down.sh -v

core-logs: ## Follow Fineract logs
	@docker compose -f $(COMPOSE_FILE) logs -f fineract

core-test: ## Health gate
	@bash $(SCRIPTS)/core-test.sh

core-flow: ## Full business flow: client -> savings -> loan -> ledger
	@bash $(SCRIPTS)/core-flow.sh

core-journal: ## Show journal entries
	@bash $(SCRIPTS)/core-journal.sh
