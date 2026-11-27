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
# Versión B: Hirschberg (divide y vencerás en espacio lineal)
# ---------------------------------------------------------------------------

def ultima_fila(x, y):
    """Última fila de la tabla L de x contra y, guardando solo dos filas.

    Devuelve una lista F de longitud len(y)+1 con F[j] = |LCS(x, y[:j])|.
    Tiempo O(len(x) * len(y)), memoria O(len(y)).
    """
    anterior = [0] * (len(y) + 1)
    for xi in x:
        actual = [0] * (len(y) + 1)
        for j in range(1, len(y) + 1):
            if xi == y[j - 1]:
                actual[j] = anterior[j - 1] + 1
            elif anterior[j] >= actual[j - 1]:
                actual[j] = anterior[j]
            else:
                actual[j] = actual[j - 1]
        anterior = actual
    return anterior


def lcs_hirschberg(x, y):
    """LCS con el algoritmo de Hirschberg (1975).

    1. Se parte x por la mitad: x = izq + der.
    2. Con ultima_fila se calcula, hacia delante, |LCS(izq, y[:k])| para todo k,
       y hacia atrás (cadenas invertidas) |LCS(der, y[k:])| para todo k.
    3. El k que maximiza la suma es un punto por el que pasa una LCS óptima.
    4. Se resuelven por recursión (izq, y[:k]) y (der, y[k:]) y se concatenan.

    Como la LCS de (x, y) también lo es de (y, x), se pone como y la cadena
    más corta para que las filas ocupen O(min(n, m)).
    """
    if len(y) > len(x):
        x, y = y, x
    return _hirschberg(x, y)


def _hirschberg(x, y):
    if not x or not y:
        return ""
    if len(x) == 1:
        return x if x in y else ""
    if len(y) == 1:
        return y if y in x else ""

    mitad = len(x) // 2
    izq, der = x[:mitad], x[mitad:]
    k = punto_de_corte(izq, der, y)
    return _hirschberg(izq, y[:k]) + _hirschberg(der, y[k:])


def punto_de_corte(izq, der, y):
    """Devuelve el k que maximiza |LCS(izq, y[:k])| + |LCS(der, y[k:])|.

    Va en una función aparte para que las dos filas se liberen antes de
    bajar en la recursión: así nunca hay más de dos filas vivas a la vez.
    """
    delante = ultima_fila(izq, y)
    detras = ultima_fila(der[::-1], y[::-1])
    m = len(y)
    return max(range(m + 1), key=lambda k: delante[k] + detras[m - k])


# ---------------------------------------------------------------------------
# Utilidades para comprobar resultados
# ---------------------------------------------------------------------------

def es_subsecuencia(s, t):
    """True si s se puede obtener borrando caracteres de t (sin reordenar)."""
    resto = iter(t)
    return all(c in resto for c in s)


VERSIONES = {
    "A_recursiva": lcs_recursiva,
    "B_hirschberg": lcs_hirschberg,
    "C_dinamica": lcs_dinamica,
}
