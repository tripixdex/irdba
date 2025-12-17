PYTHONPATH := $(PWD):$(PWD)/src

.PHONY: test run

test:
	PYTHONPATH="$(PYTHONPATH)" pytest --maxfail=1 --disable-warnings

run:
	PYTHONPATH="$(PYTHONPATH)" python -m src.cli.menu
