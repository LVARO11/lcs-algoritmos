PYTHON ?= python3

.PHONY: all test rapido cuadricula limpiar

all:
	$(PYTHON) main.py

test:
	$(PYTHON) -m unittest discover -v tests

rapido:
	$(PYTHON) main.py --rapido

cuadricula:
	$(PYTHON) cuadricula.py

limpiar:
	rm -f resultados/*_rapido.*
