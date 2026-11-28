"""Lanza pruebas, cuadrícula, experimentos y gráficas.

python3 main.py --rapido hace una pasada corta.
"""
import subprocess
import sys
import unittest
from pathlib import Path

import cuadricula
import experimentos

CARPETA = Path(__file__).resolve().parent


def main():
    rapido = "--rapido" in sys.argv

    print("1) Pruebas de corrección")
    pruebas = unittest.defaultTestLoader.discover(str(CARPETA / "tests"), top_level_dir=str(CARPETA))
    if not unittest.TextTestRunner(verbosity=1).run(pruebas).wasSuccessful():
        sys.exit("Fallan las pruebas: no se lanzan los experimentos.")

    print("\n2) Cuadrícula de suma máxima (clase del 24/11)")
    cuadricula.ejecutar()

    print("\n3) Experimentos (tiempo de CPU y memoria máxima)")
    ruta_csv = experimentos.ejecutar(rapido=rapido)
    print(f"  Resultados en {ruta_csv.relative_to(CARPETA)}")

    print("\n4) Gráficas")
    try:
        import matplotlib  # solo miro si está
    except ImportError:
        print("  sin matplotlib no hay gráficas (pip install matplotlib)")
        return
    subprocess.run([sys.executable, str(CARPETA / "graficas.py")] + (["--rapido"] if rapido else []), check=True)


if __name__ == "__main__":
    main()
