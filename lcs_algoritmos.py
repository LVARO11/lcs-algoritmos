"""Tres algoritmos para la subsecuencia común más larga (LCS) de dos cadenas.

    A. lcs_recursiva  -> recursión directa, sin memorización.
    B. lcs_hirschberg -> divide y vencerás de Hirschberg (espacio lineal).
    C. lcs_dinamica   -> programación dinámica tabular con reconstrucción.

Las tres devuelven una LCS (la cadena), no solo su longitud. Si hay varias
LCS posibles, cada versión puede devolver una distinta, pero todas tienen
la misma longitud. No se usa ninguna librería externa.
"""


# ---------------------------------------------------------------------------
# Versión A: recursiva directa
# ---------------------------------------------------------------------------

def lcs_recursiva(x, y, contador=None):
    """LCS por la definición recursiva, sin guardar resultados intermedios.

    Recurrencia sobre los prefijos x[:i] e y[:j]:
        LCS(i, 0) = LCS(0, j) = ""
        si x[i-1] == y[j-1]:  LCS(i, j) = LCS(i-1, j-1) + x[i-1]
        si no:                LCS(i, j) = la más larga de LCS(i-1, j) y LCS(i, j-1)

    Coste exponencial: los mismos (i, j) se recalculan muchas veces.
    Si se pasa `contador` (una lista [0]), se suma 1 por cada llamada.
    """
    def resolver(i, j):
        if contador is not None:
            contador[0] += 1
        if i == 0 or j == 0:
            return ""
        if x[i - 1] == y[j - 1]:
            return resolver(i - 1, j - 1) + x[i - 1]
        sin_x = resolver(i - 1, j)
        sin_y = resolver(i, j - 1)
        return sin_x if len(sin_x) >= len(sin_y) else sin_y

    return resolver(len(x), len(y))


# ---------------------------------------------------------------------------
# Versión C: programación dinámica tabular
# ---------------------------------------------------------------------------

def tabla_lcs(x, y):
    """Tabla L de (n+1) x (m+1): L[i][j] = longitud de la LCS de x[:i] e y[:j]."""
    n, m = len(x), len(y)
    L = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        fila, anterior = L[i], L[i - 1]
        xi = x[i - 1]
        for j in range(1, m + 1):
            if xi == y[j - 1]:
                fila[j] = anterior[j - 1] + 1
            elif anterior[j] >= fila[j - 1]:
                fila[j] = anterior[j]
            else:
                fila[j] = fila[j - 1]
    return L


def lcs_dinamica(x, y):
    """Rellena la tabla completa y reconstruye una LCS recorriéndola hacia atrás.

    No hace falta una segunda tabla de decisiones: en cada celda se ve
    de dónde salió el valor comparando con sus vecinas.
    """
    L = tabla_lcs(x, y)
    i, j = len(x), len(y)
    letras = []
    while i > 0 and j > 0:
        if x[i - 1] == y[j - 1]:
            letras.append(x[i - 1])
            i -= 1
            j -= 1
        elif L[i - 1][j] >= L[i][j - 1]:
            i -= 1
        else:
            j -= 1
    return "".join(reversed(letras))


# ---------------------------------------------------------------------------
# Utilidades para comprobar resultados
# ---------------------------------------------------------------------------

def es_subsecuencia(s, t):
    """True si s se puede obtener borrando caracteres de t (sin reordenar)."""
    resto = iter(t)
    return all(c in resto for c in s)
