"""Pruebas de la cuadrícula de suma máxima (clase del 24/11)."""
import unittest

from cuadricula import (EJEMPLO_CLASE, build_dp_table, cargar_matriz,
                        max_path_sum, max_path_sum_recursiva,
                        reconstruir_camino, resumir, suma_camino,
                        voraz_vecino_mayor)


class EjemploDeClase(unittest.TestCase):
    def test_suma_y_camino_3x3(self):
        self.assertEqual(max_path_sum(EJEMPLO_CLASE), 24)
        dp = build_dp_table(EJEMPLO_CLASE)
        self.assertEqual(dp, [
            [5, 8, 10],
            [6, 14, 15],
            [10, 16, 24],
        ])
        camino = reconstruir_camino(EJEMPLO_CLASE, dp)
        self.assertEqual(camino, [(0, 0), (0, 1), (1, 1), (2, 1), (2, 2)])
        self.assertEqual(suma_camino(EJEMPLO_CLASE, camino), 24)
        # En este 3×3 el voraz acierta por casualidad, como dijo Bernardo.
        suma_v, camino_v = voraz_vecino_mayor(EJEMPLO_CLASE)
        self.assertEqual(suma_v, 24)
        self.assertEqual(camino_v, camino)

    def test_llamadas_recursivas_3x3(self):
        llamadas, origen = [0], [0]
        self.assertEqual(max_path_sum_recursiva(EJEMPLO_CLASE, llamadas, origen), 24)
        self.assertEqual(llamadas[0], 19)
        self.assertEqual(origen[0], 6)


class DatasetAlumnos(unittest.TestCase):
    def test_cinco_codigos_coinciden_recursiva_y_pd(self):
        for codigo in range(1, 6):
            with self.subTest(codigo=codigo):
                grid = cargar_matriz(codigo)
                self.assertEqual((len(grid), len(grid[0])), (4, 5))
                r = resumir(grid, str(codigo))
                self.assertEqual(r["recursiva"], r["optimo"])
                self.assertEqual(r["llamadas"], 125)
                self.assertEqual(r["veces_origen"], 35)
                self.assertEqual(r["celdas_pd"], 20)
                self.assertEqual(suma_camino(grid, r["camino"]), r["optimo"])

    def test_voraz_no_siempre_optimo(self):
        """Al menos uno de los cinco casos debe mostrar que el voraz falla."""
        fallos = []
        for codigo in range(1, 6):
            r = resumir(cargar_matriz(codigo))
            if not r["voraz_optimo"]:
                fallos.append((codigo, r["voraz"], r["optimo"]))
        self.assertTrue(fallos, "se esperaba al menos un contraejemplo del voraz")


class EmpateArriba(unittest.TestCase):
    def test_empate_elige_arriba(self):
        # Desde (1,1), arriba e izquierda llegan con la misma suma (2).
        grid = [
            [1, 1],
            [1, 0],
        ]
        dp = build_dp_table(grid)
        self.assertEqual(dp[1][1], 2)
        self.assertEqual(dp[0][1], dp[1][0])
        self.assertEqual(reconstruir_camino(grid, dp), [(0, 0), (0, 1), (1, 1)])


if __name__ == "__main__":
    unittest.main()
