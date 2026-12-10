"""Utilidades comunes del Laboratorio 4 (Cálculo Numérico).

Solo usa la biblioteca estándar de Python: los métodos numéricos
(diferencias divididas, eliminación de Gauss, Lagrange) se implementan
aquí, sin reemplazarlos por funciones de librería.
"""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT / "results"
FIGURES_DIR = RESULTS_DIR / "figures"


# ----------------------------------------------------------------------
# Lectura de datos
# ----------------------------------------------------------------------
def _read_csv(path: Path) -> list[dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_lluvia() -> tuple[dict[int, float], dict[int, float]]:
    """Devuelve (registro cada 3 h, datos adicionales horarios)."""
    base: dict[int, float] = {}
    extra: dict[int, float] = {}
    for row in _read_csv(DATA_DIR / "lluvia_talca.csv"):
        valor = row["P_mm"].strip()
        if valor == "":  # t = 48: sensor sin dato
            continue
        t = int(row["t_horas"])
        dato = float(valor)
        if "adicional" in row["nota"].strip().lower():
            extra[t] = dato
        else:
            base[t] = dato
    return base, extra


def load_caudal() -> dict[int, float]:
    """Devuelve el caudal medio diario Q(t) en m3/s, indexado por t en días."""
    return {
        int(row["t_dias"]): float(row["Q_m3_s"])
        for row in _read_csv(DATA_DIR / "caudal_maule.csv")
    }


# ----------------------------------------------------------------------
# Métodos numéricos (implementación propia)
# ----------------------------------------------------------------------
def divided_diff_table(xs: list[float], ys: list[float]) -> list[list[float]]:
    """Tabla de diferencias divididas de Newton.

    T[i][j] = f[x_i, ..., x_{i+j}]. Las posiciones no usadas quedan en 0.0.
    """
    n = len(xs)
    T = [[0.0] * n for _ in range(n)]
    for i in range(n):
        T[i][0] = ys[i]
    for j in range(1, n):
        for i in range(n - j):
            T[i][j] = (T[i + 1][j - 1] - T[i][j - 1]) / (xs[i + j] - xs[i])
    return T


def newton_eval(xs: list[float], ys: list[float], t: float):
    """Evalúa el polinomio de Newton construido con los nodos dados.

    Devuelve (valor, tabla, lista_de_terminos).
    """
    T = divided_diff_table(xs, ys)
    valor = ys[0]
    producto = 1.0
    terminos = [ys[0]]
    for k in range(1, len(xs)):
        producto *= t - xs[k - 1]
        termino = T[0][k] * producto
        valor += termino
        terminos.append(termino)
    return valor, T, terminos


def gauss_solve(A: list[list[float]], b: list[float]) -> list[float]:
    """Resuelve AX = B por eliminación de Gauss con pivoteo parcial."""
    n = len(A)
    M = [list(map(float, fila)) + [float(b[i])] for i, fila in enumerate(A)]
    for c in range(n):
        piv = max(range(c, n), key=lambda r: abs(M[r][c]))
        if abs(M[piv][c]) < 1e-14:
            raise ZeroDivisionError("Matriz singular: no hay solución única.")
        M[c], M[piv] = M[piv], M[c]
        pivote = M[c][c]
        for j in range(c, n + 1):
            M[c][j] /= pivote
        for r in range(n):
            if r == c:
                continue
            factor = M[r][c]
            if factor == 0.0:
                continue
            for j in range(c, n + 1):
                M[r][j] -= factor * M[c][j]
    return [M[i][n] for i in range(n)]


def lagrange_eval(xs: list[float], ys: list[float], t: float) -> float:
    """Evalúa el polinomio interpolador en la forma de Lagrange."""
    total = 0.0
    for i in range(len(xs)):
        Li = 1.0
        for j in range(len(xs)):
            if j != i:
                Li *= (t - xs[j]) / (xs[i] - xs[j])
        total += ys[i] * Li
    return total


def central_3point(xs: list[float], ys: list[float], t: float, h: float) -> float:
    """Derivada con fórmula central de 3 puntos: (f(t+h)-f(t-h))/(2h)."""
    i = xs.index(t)
    return (ys[i + 1] - ys[i - 1]) / (2.0 * h)


# ----------------------------------------------------------------------
# Formatos y salida
# ----------------------------------------------------------------------
def fmt(x: float, nd: int = 4) -> str:
    return f"{x:.{nd}f}"


def fmt_cl(x: float, nd: int = 4) -> str:
    """Formato chileno: miles con punto y decimales con coma."""
    s = f"{x:,.{nd}f}"
    return s.replace(",", "X").replace(".", ",").replace("X", ".")


def save_csv(name: str, header: list[str], rows: list[list]) -> Path:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    path = RESULTS_DIR / name
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)
    return path


def save_md(name: str, header: list[str], rows: list[list]) -> Path:
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    path = RESULTS_DIR / name
    lineas = [
        "| " + " | ".join(header) + " |",
        "|" + "|".join(["---"] * len(header)) + "|",
    ]
    for fila in rows:
        lineas.append("| " + " | ".join(str(c) for c in fila) + " |")
    path.write_text("\n".join(lineas) + "\n", encoding="utf-8")
    return path
