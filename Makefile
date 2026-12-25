# The one place this repository's checks are defined. The agents' hooks in tools/hooks, CI and
# people all run these targets, so a check is written once.
#
#   make check-fast            no network: what a session has to pass before it stops
#   make check-full            check-fast, then the games table against the homepage, shellcheck and
#                              the tests of the hooks and tools: what CI runs
#   make lint-file FILE=path   the quick check for one file, run after each edit
#   make test                  the unit tests

SHELL_SCRIPTS := tools/hooks/lib.sh tools/hooks/lint-changed.sh tools/hooks/stop-check.sh \
	tools/blast-radius tools/lint-file tools/test-kit

.PHONY: check-fast check-full check-games check-kit check-shell lint-file test

test:
	python3 -m unittest discover -s .github/scripts

check-fast: test
	python3 .github/scripts/check_repo.py

# Fetches the homepage's published games.json, so it is not part of check-fast.
check-games:
	python3 .github/scripts/games_table.py --check

check-shell:
	shellcheck -x $(SHELL_SCRIPTS)

# The hooks and tools against made-up hook input and throwaway repositories.
check-kit:
	tools/test-kit -q

check-full: check-fast check-games check-shell check-kit

# FILE comes from the environment, where make puts it, and not through make's own expansion.
lint-file:
	@tools/lint-file "$$FILE"
