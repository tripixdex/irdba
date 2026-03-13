PYTHONPATH := $(PWD):$(PWD)/src
CC ?= cc

.PHONY: test run web c-run

test:
	PYTHONPATH="$(PYTHONPATH)" pytest --maxfail=1 --disable-warnings

run:
	PYTHONPATH="$(PYTHONPATH)" python -m src.cli.menu

web:
	PYTHONPATH="$(PYTHONPATH)" streamlit run webui/app.py

c-run:
	$(CC) -std=c11 -Wall -Wextra -O2 c_runtime/main.c -lsqlite3 -o c_runtime/irdba_c
	./c_runtime/irdba_c
