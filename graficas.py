"""Tablas y gráficas a partir de resultados/mediciones.csv."""
import csv
import math
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTADOS = Path(__file__).resolve().parent / "resultados"
COLORES = {"A_recursiva": "#9b6a5a", "B_hirschberg": "#4f6d8a", "C_dinamica": "#7a8f6a"}
ETIQUETAS = {"A_recursiva": "A · recursiva", "B_hirschberg": "B · Hirschberg",
             "C_dinamica": "C · PD tabular"}

plt.rcParams.update({"font.size": 16.5, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#dddddd", "grid.linewidth": 0.6})


def leer(nombre):
    with open(RESULTADOS / nombre, encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    for fila in filas:
        for campo in ("n", "long_lcs", "reps"):
            fila[campo] = int(fila[campo])
        for campo in ("cpu_mediana_s", "pico_tracemalloc_kib", "rss_base_mib", "rss_pico_mib"):
            fila[campo] = float(fila[campo])
    return filas


def serie(filas, nombre_serie, version):
    puntos = [f for f in filas if f["serie"] == nombre_serie and f["version"] == version]
    return sorted(puntos, key=lambda f: f["n"])


def grafica_tiempo_y_memoria(filas, sufijo):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.5, 4.9))
    for version in COLORES:
        puntos = serie(filas, "aleatoria", version)
        n = [p["n"] for p in puntos]
        ax1.plot(n, [max(p["cpu_mediana_s"], 1e-6) for p in puntos], "o-", ms=4,
                 color=COLORES[version], label=ETIQUETAS[version])
        ax2.plot(n, [p["pico_tracemalloc_kib"] for p in puntos], "o-", ms=4,
                 color=COLORES[version], label=ETIQUETAS[version])
    for ax, titulo in ((ax1, "Tiempo de CPU (mediana, s)"), (ax2, "Pico de memoria del algoritmo (KiB)")):
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlabel("longitud de cada cadena (n = m)")
        ax.set_title(titulo, fontsize=16.5)
    manejadores, etiquetas = ax1.get_legend_handles_labels()
    fig.legend(manejadores, etiquetas, loc="lower center", ncol=3, frameon=False, fontsize=15)
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    fig.savefig(RESULTADOS / f"fig_tiempo_memoria{sufijo}.png", dpi=200)
    plt.close(fig)


def grafica_peor_caso(filas, sufijo):
    puntos = serie(filas, "peor_caso_A", "A_recursiva")
    if not puntos:
        return
    n = [p["n"] for p in puntos]
    medidas = [int(p["llamadas"]) for p in puntos]
    teoria = [2 * math.comb(2 * k, k) - 1 for k in n]
    fig, ax = plt.subplots(figsize=(6, 4.2))
    ax.plot(n, teoria, "-", color="#999999", label="2·C(2n, n) − 1 (teórico)")
    ax.plot(n, medidas, "o", color=COLORES["A_recursiva"], label="llamadas medidas")
    ax.set_yscale("log")
    ax.set_xlabel("n = m (sin símbolos comunes)")
    ax.set_title("Versión A en el peor caso", fontsize=16.5)
    ax.legend(frameon=False, fontsize=15)
    fig.tight_layout()
    fig.savefig(RESULTADOS / f"fig_peor_caso_A{sufijo}.png", dpi=200)
    plt.close(fig)


def pendiente_loglog(puntos, campo):
    """Pendiente de log(campo) frente a log(n): el exponente k de n^k."""
    xs = [math.log(p["n"]) for p in puntos]
    ys = [math.log(p[campo]) for p in puntos]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    return sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / sum((a - mx) ** 2 for a in xs)


def resumen(filas):
    print("\nExponentes estimados (pendiente log-log entre n = 500 y n = 4000):")
    for version in ("B_hirschberg", "C_dinamica"):
        puntos = [p for p in serie(filas, "aleatoria", version) if p["n"] >= 500]
        if len(puntos) >= 2:
            print(f"  {version:13} tiempo ~ n^{pendiente_loglog(puntos, 'cpu_mediana_s'):.2f}"
                  f"   memoria ~ n^{pendiente_loglog(puntos, 'pico_tracemalloc_kib'):.2f}")
    a = serie(filas, "aleatoria", "A_recursiva")
    if len(a) >= 2:
        factor = (int(a[-1]["llamadas"]) / int(a[0]["llamadas"])) ** (1 / (a[-1]["n"] - a[0]["n"]))
        por_llamada = a[-1]["cpu_mediana_s"] / int(a[-1]["llamadas"])
        log10_llamadas = math.log10(int(a[-1]["llamadas"])) + (1000 - a[-1]["n"]) * math.log10(factor)
        print(f"  A_recursiva: las llamadas crecen ~x{factor:.2f} por cada símbolo más; "
              f"{por_llamada * 1e9:.0f} ns por llamada; extrapolado a n = 1000: "
              f"~10^{log10_llamadas:.0f} llamadas")


if __name__ == "__main__":
    rapido = "--rapido" in sys.argv
    sufijo = "_rapido" if rapido else ""
    filas = leer(f"mediciones{sufijo}.csv")
    grafica_tiempo_y_memoria(filas, sufijo)
    grafica_peor_caso(filas, sufijo)
    resumen(filas)
