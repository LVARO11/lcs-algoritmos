"""Pruebas de las tres versiones. Se ejecutan con: python3 -m unittest -v"""
import itertools
import random
import unittest

from lcs_algoritmos import (VERSIONES, es_subsecuencia, lcs_dinamica,
                            lcs_hirschberg, lcs_recursiva, ultima_fila)


def lcs_fuerza_bruta(x, y):
    """Longitud de la LCS probando todas las subsecuencias de x (solo cadenas cortas)."""
    for k in range(len(x), -1, -1):
        for indices in itertools.combinations(range(len(x)), k):
            if es_subsecuencia("".join(x[i] for i in indices), y):
                return k
    return 0


class CasosConocidos(unittest.TestCase):
    CASOS = [
        ("", "", 0),
        ("ABC", "", 0),
        ("", "ABC", 0),
        ("A", "A", 1),
        ("A", "B", 0),
        ("ABC", "DEF", 0),
        ("ABCBDAB", "BDCABA", 4),      # ejemplo clásico de Cormen et al.
        ("AGGTAB", "GXTXAYB", 4),      # GTAB
        ("GATTACA", "GATTACA", 7),
        ("XMJYAUZ", "MZJAWXU", 4),     # MJAU
    ]

    def test_longitud_y_validez(self):
        for x, y, esperada in self.CASOS:
            for nombre, funcion in VERSIONES.items():
                with self.subTest(version=nombre, x=x, y=y):
                    r = funcion(x, y)
                    self.assertEqual(len(r), esperada)
                    self.assertTrue(es_subsecuencia(r, x))
                    self.assertTrue(es_subsecuencia(r, y))


class ComparacionAleatoria(unittest.TestCase):
    def test_coinciden_con_fuerza_bruta(self):
        """En cadenas cortas, las tres versiones dan la longitud óptima."""
        rnd = random.Random(1)
        for _ in range(150):
            x = "".join(rnd.choice("ACGT") for _ in range(rnd.randint(0, 9)))
            y = "".join(rnd.choice("ACGT") for _ in range(rnd.randint(0, 9)))
            optima = lcs_fuerza_bruta(x, y)
            for nombre, funcion in VERSIONES.items():
                with self.subTest(version=nombre, x=x, y=y):
                    r = funcion(x, y)
                    self.assertEqual(len(r), optima)
                    self.assertTrue(es_subsecuencia(r, x) and es_subsecuencia(r, y))

    def test_b_y_c_en_cadenas_largas(self):
        """B y C coinciden en longitud en cadenas de cientos de símbolos."""
        rnd = random.Random(2)
        for n, m, alfabeto in [(300, 200, "ACGT"), (257, 400, "AB"), (500, 500, "ACGT")]:
            x = "".join(rnd.choice(alfabeto) for _ in range(n))
            y = "".join(rnd.choice(alfabeto) for _ in range(m))
            b, c = lcs_hirschberg(x, y), lcs_dinamica(x, y)
            self.assertEqual(len(b), len(c))
            for r in (b, c):
                self.assertTrue(es_subsecuencia(r, x) and es_subsecuencia(r, y))


class PiezasInternas(unittest.TestCase):
    def test_ultima_fila_igual_a_tabla(self):
        x, y = "ABCBDAB", "BDCABA"
        L = [[len(lcs_dinamica(x[:i], y[:j])) for j in range(len(y) + 1)]
             for i in range(len(x) + 1)]
        self.assertEqual(ultima_fila(x, y), L[-1])

    def test_llamadas_peor_caso(self):
        """Sin caracteres comunes, la versión A hace exactamente 2*C(n+m, n) - 1 llamadas."""
        from math import comb
        for n, m in [(1, 1), (3, 2), (5, 5), (8, 6)]:
            contador = [0]
            lcs_recursiva("a" * n, "b" * m, contador)
            self.assertEqual(contador[0], 2 * comb(n + m, n) - 1)


if __name__ == "__main__":
    unittest.main()
