# LCS: actividad 1 de DAA

Álvaro Santiago Amador, Grado en Informática (UNIPRO).

Tres versiones de la LCS de dos cadenas, comparando tiempo de CPU y memoria:

| Versión | Función | Técnica | Tiempo | Memoria |
|---|---|---|---|---|
| A | `lcs_recursiva` | recursión directa sin memorización | exponencial, Θ(C(n+m, n)) en el peor caso | O(n + m) (pila) |
| B | `lcs_hirschberg` | divide y vencerás de Hirschberg | Θ(n·m) | O(min(n, m)) para las filas de la PD |
| C | `lcs_dinamica` | programación dinámica tabular + reconstrucción | Θ(n·m) | Θ(n·m) |

No uso ninguna librería de LCS. Las tres devuelven la subsecuencia, no solo la longitud.

También está la cuadrícula de suma máxima de la clase del 24/11 (`cuadricula.py`), con `datos/dataset_alumnos.csv`. Uso la fila 3 (`CODIGO_LISTA = 3`); otra con `python3 cuadricula.py --codigo N`.

## Requisitos

- Python 3.8 o posterior.
- `matplotlib` solo para las gráficas (`pip install -r requirements.txt`).

## Ejecutar

```bash
make            # o bien: python3 main.py
```

Hace esto:

1. Pruebas de corrección (`tests/test_lcs.py` y `tests/test_cuadricula.py`).
2. Cuadrícula de suma máxima (ejemplo 3×3 de clase y dataset de alumnos).
3. Experimentos (`experimentos.py`): genera las parejas en `datos/`, mide cada versión en un proceso nuevo y escribe `resultados/mediciones.csv`.
4. Gráficas (`graficas.py`): `resultados/fig_tiempo_memoria.png` y `resultados/fig_peor_caso_A.png`, y saca por pantalla los exponentes estimados.

Tarda unos minutos, casi todo es la versión A con n = 20. A no se lanza con n = 1000: pasa el límite de recursión de Python y, aunque no lo pasara, no acabaría nunca (con n = 22 ya son unos 6 minutos). Otros objetivos:

```bash
make rapido       # lo mismo con tamaños pequeños, en segundos
make test         # solo las pruebas
make cuadricula   # solo la cuadrícula
```

## Datos

- Serie aleatoria: cadenas sobre {A, C, G, T}, n = m ∈ {8, 11, 14, 17, 20} (A, B y C) y {250, 500, 1000, 2000, 4000} (B y C). Semilla fija (2026 + n), así que se regeneran iguales.
- Serie de peor caso para A: `"A"*n` frente a `"C"*n`, n ∈ {4, 6, 8, 10, 12}.
- Cuadrícula: `datos/dataset_alumnos.csv` (cinco matrices 4×5) y el ejemplo 3×3 de la clase.

## Medidas

- Tiempo de CPU: `time.process_time()`, mediana de 3 ejecuciones.
- Memoria: pico de `tracemalloc` (memoria reservada por el algoritmo) y pico de memoria residente del proceso (`ru_maxrss`).

## Estructura

```
lcs_algoritmos.py   versiones A, B y C de la LCS
cuadricula.py       suma máxima en una cuadrícula (clase del 24/11)
experimentos.py     generación de datos y medidas
graficas.py         figuras y exponentes
main.py             punto de entrada
tests/              pruebas (unittest)
datos/              parejas de LCS y dataset_alumnos.csv
resultados/         CSV, figuras y salida de la última ejecución
```
