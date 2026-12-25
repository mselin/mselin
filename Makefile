# The one place this repository's checks are defined. The agents' hooks in tools/hooks, CI and
# people all run these targets, so a check is written once.
#
#   make check-fast            no network: what a session has to pass before it stops
#   make check-full            check-fast, then the games table against the homepage, shellcheck,
#                              the tests of the hooks and tools, and every gate: what CI runs
#   make lint-file FILE=path   the quick check for one file, run after each edit
#   make test                  the unit tests
#   make gates                 the gates whose analyzer is installed (part of check-fast)
#   make gates-all             every gate; one whose analyzer is missing fails
#   make gates-tools           install the analyzers, as CI does

SHELL_SCRIPTS := tools/hooks/lib.sh tools/hooks/lint-changed.sh tools/hooks/stop-check.sh \
	tools/gates/run tools/gates/introduced tools/gates/lib.sh \
	tools/blast-radius tools/lint-file tools/test-kit docs/agentic-coding/apply

.PHONY: check-fast check-full check-games check-kit check-shell gates-tools lint-file test

test:
	python3 -m unittest discover -s .github/scripts

# The gates come last: the Stop hook hands an agent the end of this output.
check-fast: test
	python3 .github/scripts/check_repo.py
	@tools/gates/run fast

# Fetches the homepage's published games.json, so it is not part of check-fast.
check-games:
	python3 .github/scripts/games_table.py --check

check-shell:
	shellcheck -x $(SHELL_SCRIPTS)

# The hooks and tools against made-up hook input and throwaway repositories.
check-kit:
	tools/test-kit -q

check-full: check-fast check-games check-shell check-kit gates-all

# The analyzers behind the gates, at the versions they were tested with. Nothing installs them
# in a session: CI runs this, and so can a person.
gates-tools:
	pipx install ruff==0.16.9
	pipx install vulture==2.16
	npm install --global jscpd@5.4.4

# FILE comes from the environment, where make puts it, and not through make's own expansion.
lint-file:
	@tools/lint-file "$$FILE"

# gates, gates-all and gates-report. Included last, so that `make` alone still runs the tests.
include tools/gates/gates.mk
