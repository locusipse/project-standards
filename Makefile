BASE ?= HEAD
# Targets for the rule index (std:rule-index). The guides need no build;
# these only rebuild and check index/rules.json.

.PHONY: help index check test

help:
	@echo "make index   rebuild index/rules.json from the rule entries"
	@echo "make check   fail on a malformed entry, a duplicate ID or a stale index"
	@echo "make test    run the index tool's tests; fails if none ran"

index:
	@tools/rule_index.py

check:
	@tools/rule_index.py --check --base "$(BASE)"

test:
	@out=$$(python3 -m unittest discover -s tools -p 'test_*.py' 2>&1); status=$$?; echo "$$out"; \
	  [ $$status -eq 0 ] && echo "$$out" | grep -Eq '^Ran [1-9][0-9]* tests?' \
	  || { echo "FAIL: a test failed or none ran" >&2; exit 1; }
