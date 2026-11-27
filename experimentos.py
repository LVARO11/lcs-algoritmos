"""Experimentos: tiempo de CPU y memoria máxima de las tres versiones.

Cada medida se hace en un proceso hijo nuevo, para que la memoria de una
ejecución no contamine la siguiente. El hijo:
  1. ejecuta la versión `reps` veces y guarda la mediana de time.process_time();
  2. lee el pico de memoria residente del proceso (ru_maxrss);
  3. vuelve a ejecutarla una vez con tracemalloc para medir el pico de memoria
     reservada por el propio algoritmo (sin contar el intérprete).
Los resultados se guardan en resultados/mediciones.csv.
"""
import csv
import json
import random
import resource
import statistics
import subprocess
import sys
import time
import tracemalloc
from pathlib import Path

from lcs_algoritmos import VERSIONES, es_subsecuencia, lcs_recursiva

CARPETA = Path(__file__).resolve().parent
DATOS = CARPETA / "datos"
RESULTADOS = CARPETA / "resultados"

ALFABETO = "ACGT"
SEMILLA = 2026

# Serie 1: parejas aleatorias. La versión A solo entra en las cortas (ver informe).
TAMANOS_CON_A = [8, 11, 14, 17, 20]
TAMANOS_SIN_A = [250, 500, 1000, 2000, 4000]
# Serie 2: peor caso de A (sin ningún símbolo en común).
TAMANOS_PEOR_CASO_A = [4, 6, 8, 10, 12]
REPETICIONES = 3


def generar_pareja(n, semilla):
    rnd = random.Random(semilla)
    x = "".join(rnd.choice(ALFABETO) for _ in range(n))
    y = "".join(rnd.choice(ALFABETO) for _ in range(n))
    return x, y


def guardar_pareja(nombre, x, y):
    ruta = DATOS / f"{nombre}.txt"
    ruta.write_text(x + "\n" + y + "\n", encoding="utf-8")
    return ruta


def rss_mib():
    # En Linux ru_maxrss viene en KiB.
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


def medir_en_este_proceso(version, ruta, reps):
    """Lo que ejecuta el proceso hijo. Devuelve un dict con las medidas."""
    x, y = ruta.read_text(encoding="utf-8").split("\n")[:2]
    funcion = VERSIONES[version]
    rss_base = rss_mib()

    tiempos = []
    for _ in range(reps):
        inicio = time.process_time()
        resultado = funcion(x, y)
        tiempos.append(time.process_time() - inicio)
    rss_pico = rss_mib()

    tracemalloc.start()
    funcion(x, y)
    _, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    llamadas = ""
    if version == "A_recursiva":
        contador = [0]
        lcs_recursiva(x, y, contador)
        llamadas = contador[0]

    return {
        "version": version,
        "n": len(x),
        "m": len(y),
        "long_lcs": len(resultado),
        "lcs_valida": es_subsecuencia(resultado, x) and es_subsecuencia(resultado, y),
        "cpu_mediana_s": statistics.median(tiempos),
        "cpu_min_s": min(tiempos),
        "reps": reps,
        "pico_tracemalloc_kib": pico / 1024,
        "rss_base_mib": rss_base,
        "rss_pico_mib": rss_pico,
        "llamadas": llamadas,
    }


def medir(version, ruta, reps):
    """Lanza un proceso hijo que mide una versión sobre una pareja."""
    salida = subprocess.run(
        [sys.executable, str(CARPETA / "experimentos.py"), "--hijo", version, str(ruta), str(reps)],
        capture_output=True, text=True,
    )
    if salida.returncode != 0:
        raise RuntimeError(f"Falló la medida de {version} con {ruta.name}:\n{salida.stderr}")
    return json.loads(salida.stdout)


def ejecutar(rapido=False):
    DATOS.mkdir(exist_ok=True)
    RESULTADOS.mkdir(exist_ok=True)
    con_a, sin_a, peor = TAMANOS_CON_A, TAMANOS_SIN_A, TAMANOS_PEOR_CASO_A
    reps = REPETICIONES
    if rapido:  # para probar que todo funciona en pocos segundos
        con_a, sin_a, peor, reps = [6, 8, 10], [100, 200], [4, 6], 1

    trabajos = []
    for n in con_a:
        ruta = guardar_pareja(f"aleatoria_{n:04d}", *generar_pareja(n, SEMILLA + n))
        trabajos += [("aleatoria", v, ruta) for v in VERSIONES]
    for n in sin_a:
        ruta = guardar_pareja(f"aleatoria_{n:04d}", *generar_pareja(n, SEMILLA + n))
        trabajos += [("aleatoria", v, ruta) for v in ("B_hirschberg", "C_dinamica")]
    for n in peor:
        ruta = guardar_pareja(f"peor_caso_A_{n:02d}", "A" * n, "C" * n)
        trabajos.append(("peor_caso_A", "A_recursiva", ruta))

    filas = []
    for serie, version, ruta in trabajos:
        fila = {"serie": serie, **medir(version, ruta, reps)}
        filas.append(fila)
        print(f"  {serie:12} {version:13} n={fila['n']:5}  |LCS|={fila['long_lcs']:5}  "
              f"CPU={fila['cpu_mediana_s']:.4f} s  pico={fila['pico_tracemalloc_kib']:.1f} KiB",
              flush=True)

    comprobar_coherencia(filas)
    nombre = "mediciones_rapido.csv" if rapido else "mediciones.csv"
    with open(RESULTADOS / nombre, "w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=list(filas[0].keys()))
        escritor.writeheader()
        escritor.writerows(filas)
    return RESULTADOS / nombre


def comprobar_coherencia(filas):
    """Todas las versiones deben dar una LCS válida y de la misma longitud por pareja."""
    longitudes = {}
    for f in filas:
        assert f["lcs_valida"], f"LCS no válida: {f}"
        longitudes.setdefault((f["serie"], f["n"]), set()).add(f["long_lcs"])
    distintas = {k: v for k, v in longitudes.items() if len(v) > 1}
    assert not distintas, f"Longitudes distintas entre versiones: {distintas}"
    print("  Comprobado: en cada pareja todas las versiones dan una LCS válida de igual longitud.")


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "--hijo":
        print(json.dumps(medir_en_este_proceso(sys.argv[2], Path(sys.argv[3]), int(sys.argv[4]))))
    else:
        ejecutar(rapido="--rapido" in sys.argv)
