"""Suma máxima en una cuadrícula (clase del 24/11).

Solo derecha o abajo. Hay versión recursiva y con tabla, como en la LCS.
Si empatan, elijo arriba. Uso la fila 3; con --codigo N pruebo otra.
"""
import argparse
import csv
from pathlib import Path

# Fila de datos/dataset_alumnos.csv que uso (1 a 5).
CODIGO_LISTA = 3

CARPETA = Path(__file__).resolve().parent
CSV_ALUMNOS = CARPETA / "datos" / "dataset_alumnos.csv"

# Ejemplo 3×3 de la clase (suma máxima 24; camino 5-3-6-2-8).
EJEMPLO_CLASE = [
    [5, 3, 2],
    [1, 6, 1],
    [4, 2, 8],
]


def max_path_sum_recursiva(grid, contador=None, veces_origen=None):
    """Sin guardar nada. Cada celda suma el máximo de llegar desde arriba o desde la izquierda."""
    def f(i, j):
        if contador is not None:
            contador[0] += 1
        if i == 0 and j == 0:
            if veces_origen is not None:
                veces_origen[0] += 1
            return grid[0][0]
        opciones = []
        if i > 0:
            opciones.append(f(i - 1, j))
        if j > 0:
            opciones.append(f(i, j - 1))
        return grid[i][j] + max(opciones)

    return f(len(grid) - 1, len(grid[0]) - 1)


def build_dp_table(grid):
    """Tabla dp[i][j] = mejor suma al llegar a (i, j)."""
    if not grid or not grid[0]:
        return []
    m, n = len(grid), len(grid[0])
    dp = [[0] * n for _ in range(m)]
    dp[0][0] = grid[0][0]
    for j in range(1, n):
        dp[0][j] = grid[0][j] + dp[0][j - 1]
    for i in range(1, m):
        dp[i][0] = grid[i][0] + dp[i - 1][0]
    for i in range(1, m):
        for j in range(1, n):
            dp[i][j] = grid[i][j] + max(dp[i - 1][j], dp[i][j - 1])
    return dp


def max_path_sum(grid):
    """Suma máxima con la tabla. Tiempo y memoria Θ(m·n)."""
    dp = build_dp_table(grid)
    return dp[-1][-1] if dp else 0


def reconstruir_camino(grid, dp=None):
    """Camino óptimo. Si empatan arriba e izquierda, elijo arriba."""
    if dp is None:
        dp = build_dp_table(grid)
    if not dp:
        return []
    i, j = len(dp) - 1, len(dp[0]) - 1
    camino = [(i, j)]
    while (i, j) != (0, 0):
        if i > 0 and j > 0:
            if dp[i - 1][j] >= dp[i][j - 1]:
                i -= 1
            else:
                j -= 1
        elif i > 0:
            i -= 1
        else:
            j -= 1
        camino.append((i, j))
    camino.reverse()
    return camino


def suma_camino(grid, camino):
    return sum(grid[i][j] for i, j in camino)


def voraz_vecino_mayor(grid):
    """En cada paso va al vecino mayor. No siempre acierta."""
    m, n = len(grid), len(grid[0])
    i = j = 0
    camino = [(0, 0)]
    while (i, j) != (m - 1, n - 1):
        abajo = grid[i + 1][j] if i + 1 < m else None
        derecha = grid[i][j + 1] if j + 1 < n else None
        if abajo is None:
            j += 1
        elif derecha is None:
            i += 1
        elif abajo >= derecha:
            i += 1
        else:
            j += 1
        camino.append((i, j))
    return suma_camino(grid, camino), camino


def cargar_matriz(codigo, ruta=None):
    """Matriz 4×5 del alumno con ese código (1 a 5) en dataset_alumnos.csv."""
    ruta = Path(ruta) if ruta else CSV_ALUMNOS
    with open(ruta, encoding="utf-8") as f:
        filas = list(csv.DictReader(f))
    fila = next((r for r in filas if int(r["codigo"]) == int(codigo)), None)
    if fila is None:
        raise KeyError(f"No hay matriz para el código {codigo} en {ruta}")
    m, n = int(fila["m"]), int(fila["n"])
    return [[int(fila[f"c{i}_{j}"]) for j in range(n)] for i in range(m)]


def codigos_disponibles(ruta=None):
    ruta = Path(ruta) if ruta else CSV_ALUMNOS
    with open(ruta, encoding="utf-8") as f:
        return [int(r["codigo"]) for r in csv.DictReader(f)]


def resumir(grid, etiqueta=""):
    """PD, recursión si cabe, voraz y el camino."""
    dp = build_dp_table(grid)
    optimo = dp[-1][-1]
    camino = reconstruir_camino(grid, dp)
    suma_v, camino_v = voraz_vecino_mayor(grid)
    m, n = len(grid), len(grid[0])
    resultado = {
        "etiqueta": etiqueta,
        "m": m,
        "n": n,
        "optimo": optimo,
        "camino": camino,
        "valores_camino": [grid[i][j] for i, j in camino],
        "voraz": suma_v,
        "camino_voraz": camino_v,
        "voraz_optimo": suma_v == optimo,
        "celdas_pd": m * n,
    }
    if m * n <= 30:
        llamadas = [0]
        origen = [0]
        rec = max_path_sum_recursiva(grid, llamadas, origen)
        resultado["recursiva"] = rec
        resultado["llamadas"] = llamadas[0]
        resultado["veces_origen"] = origen[0]
    return resultado


def texto_resumen(r):
    vals = "+".join(str(v) for v in r["valores_camino"])
    lineas = [
        f"{r['etiqueta']}: matriz {r['m']}×{r['n']}, suma máxima {r['optimo']} "
        f"({vals}), camino {r['camino']}.",
        f"  Voraz (vecino mayor): {r['voraz']}"
        + (" (coincide con el óptimo)." if r["voraz_optimo"] else " (no es óptimo)."),
    ]
    if "llamadas" in r:
        lineas.append(
            f"  Recursión ingenua: {r['llamadas']} llamadas "
            f"(f(0,0) se calcula {r['veces_origen']} veces); "
            f"PD: {r['celdas_pd']} celdas."
        )
    return "\n".join(lineas)


def ejecutar(codigo=None):
    """Imprime el ejemplo de clase y la fila del dataset."""
    print(texto_resumen(resumir(EJEMPLO_CLASE, "Ejemplo de clase 3×3")))
    codigo = CODIGO_LISTA if codigo is None else codigo
    if codigo is not None:
        r = resumir(cargar_matriz(codigo), f"Código de lista {codigo}")
        print(texto_resumen(r))
        return r
    print("CODIGO_LISTA no está fijado; se calculan los cinco casos del dataset.")
    resultados = []
    for c in codigos_disponibles():
        r = resumir(cargar_matriz(c), f"Código de lista {c}")
        print(texto_resumen(r))
        resultados.append(r)
    return resultados


def main(argv=None):
    parser = argparse.ArgumentParser(description="Suma máxima en una cuadrícula")
    parser.add_argument("--codigo", type=int, default=None,
                        help="código de lista (1 a 5); si no se indica, se usa CODIGO_LISTA")
    args = parser.parse_args(argv)
    ejecutar(args.codigo)


if __name__ == "__main__":
    main()
