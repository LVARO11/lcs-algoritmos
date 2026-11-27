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
# Utilidades para comprobar resultados
# ---------------------------------------------------------------------------

def es_subsecuencia(s, t):
    """True si s se puede obtener borrando caracteres de t (sin reordenar)."""
    resto = iter(t)
    return all(c in resto for c in s)
