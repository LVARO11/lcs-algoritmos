"""Tres formas de calcular la LCS de dos cadenas.

A es recursiva, B es Hirschberg y C usa una tabla.
Devuelven la cadena, no solo la longitud.
"""


# Versión A, recursiva
def lcs_recursiva(x, y, contador=None):
    """Sin guardar nada. Si coinciden se añade la letra; si no, la rama más larga."""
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


def tabla_lcs(x, y):
    """Longitud de la LCS de cada par de prefijos."""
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


# Versión C, con tabla
def lcs_dinamica(x, y):
    """Rellena la tabla y recupera una cadena yendo hacia atrás."""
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


def ultima_fila(x, y):
    """Última fila de la tabla, guardando solo dos filas."""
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


# Versión B, Hirschberg
def lcs_hirschberg(x, y):
    """Parte una cadena por la mitad y junta las dos mitades. Gasta poca memoria."""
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
    """Dónde cortar y para que la suma de las dos mitades sea máxima."""
    delante = ultima_fila(izq, y)
    detras = ultima_fila(der[::-1], y[::-1])
    m = len(y)
    return max(range(m + 1), key=lambda k: delante[k] + detras[m - k])


def es_subsecuencia(s, t):
    """True si s sale de t borrando letras, sin cambiar el orden."""
    resto = iter(t)
    return all(c in resto for c in s)


VERSIONES = {
    "A_recursiva": lcs_recursiva,
    "B_hirschberg": lcs_hirschberg,
    "C_dinamica": lcs_dinamica,
}
