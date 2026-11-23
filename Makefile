PYTHON ?= python3

.PHONY: all test rapido limpiar

all:
	$(PYTHON) main.py

test:
	$(PYTHON) -m unittest discover -v tests

rapido:
	$(PYTHON) main.py --rapido

limpiar:
	rm -f resultados/*_rapido.* 
