"""Pregunta 2 - Vandermonde y Lagrange: peak de la crecida del Maule.

Laboratorio 4 - Cálculo Numérico.
Ejecutar:  python src/p2_vandermonde_lagrange.py
"""

from __future__ import annotations

import math
import sys
from datetime import datetime, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from utils import (  # noqa: E402
    fmt,
    gauss_solve,
    lagrange_eval,
    load_caudal,
    save_csv,
    save_md,
)

S = [0, 1, 2, 3]
INICIO = datetime(2023, 6, 22, 0, 0)  # t = 0 -> 22 jun 00:00


def fecha_desde_t(t: float) -> str:
    instante = INICIO + timedelta(days=t)
    return instante.strftime("%d/%m/%Y %H:%M")


def main() -> None:
    caudal = load_caudal()
    ys = [caudal[t] for t in S]

    print("PREGUNTA 2 - VANDERMONDE Y LAGRANGE")
    print("\nNodos S = {0, 1, 2, 3} (22 al 25 de junio):")
    for t, q in zip(S, ys):
        print(f"  t = {t} d -> Q = {q:8.2f} m3/s")

    # ------------------------------------------------------------------
    # 1) Sistema de Vandermonde 4x4
    # ------------------------------------------------------------------
    A = [[t**3, t**2, t, 1.0] for t in S]
    b = ys

    print("\nSistema A X = B (Vandermonde):")
    for fila, bi in zip(A, b):
        print("  [" + "  ".join(f"{v:>10.2f}" for v in fila) + f"] [a] = [{bi:>8.2f}]")

    coef = gauss_solve(A, b)  # [a3, a2, a1, a0]
    a3, a2, a1, a0 = coef

    print("\nSolución:")
    print(f"  a3 = {a3:.6f}")
    print(f"  a2 = {a2:.6f}")
    print(f"  a1 = {a1:.6f}")
    print(f"  a0 = {a0:.6f}")
    print(f"  P3(t) = {a3:.6f} t^3 + {a2:.6f} t^2 + {a1:.6f} t + {a0:.6f}")

    def P3(t: float) -> float:
        return a3 * t**3 + a2 * t**2 + a1 * t + a0

    # ------------------------------------------------------------------
    # 2) Forma de Lagrange y verificación en t = 2,5
    # ------------------------------------------------------------------
    val_vander = P3(2.5)
    val_lagrange = lagrange_eval(S, ys, 2.5)

    print("\nVerificación en t = 2,5 d:")
    print(f"  Vandermonde: P3(2,5) = {fmt(val_vander)} m3/s")
    print(f"  Lagrange   : P3(2,5) = {fmt(val_lagrange)} m3/s")
    print(f"  Diferencia = {abs(val_vander - val_lagrange):.3e} m3/s")

    # ------------------------------------------------------------------
    # 3) Derivada, raíces y peak del polinomio cúbico
    # ------------------------------------------------------------------
    Aq = 3.0 * a3
    Bq = 2.0 * a2
    Cq = a1
    disc = Bq**2 - 4.0 * Aq * Cq
    raiz1 = (-Bq + math.sqrt(disc)) / (2.0 * Aq)
    raiz2 = (-Bq - math.sqrt(disc)) / (2.0 * Aq)

    print("\nDerivada:")
    print(f"  P3'(t) = {Aq:.6f} t^2 + {Bq:.6f} t + {Cq:.6f}")
    print(f"  Discriminante = {disc:.4f}")
    print(f"  Raíces: t1 = {fmt(raiz1)} d,  t2 = {fmt(raiz2)} d")

    candidatas = [r for r in (raiz1, raiz2) if 0.0 <= r <= 3.0]
    t_peak = candidatas[0]
    q_peak = P3(t_peak)

    print(f"  Raíz con sentido físico (0 <= t <= 3): t* = {fmt(t_peak)} d")
    print(f"  Caudal máximo P3(t*) = {fmt(q_peak)} m3/s")
    print(f"  Fecha y hora aproximada: {fecha_desde_t(t_peak)}")

    # ------------------------------------------------------------------
    # 4) Repetir con el polinomio de grado 2 por S = {1, 2, 3}
    # ------------------------------------------------------------------
    S2 = [1, 2, 3]
    ys2 = [caudal[t] for t in S2]
    A2 = [[t**2, t, 1.0] for t in S2]
    b2 = ys2
    c2, b2c, a2c = gauss_solve(A2, b2)

    def P2(t: float) -> float:
        return c2 * t**2 + b2c * t + a2c

    t_peak2 = -b2c / (2.0 * c2)
    q_peak2 = P2(t_peak2)

    print("\nPolinomio de grado 2 con S = {1, 2, 3}:")
    print(f"  P2(t) = {c2:.6f} t^2 + {b2c:.6f} t + {a2c:.6f}")
    print(f"  P2'(t) = 0  =>  t* = {fmt(t_peak2)} d")
    print(f"  Caudal máximo P2(t*) = {fmt(q_peak2)} m3/s")
    print(f"  Fecha y hora aproximada: {fecha_desde_t(t_peak2)}")

    print("\nComparación de peaks:")
    print(f"  Cúbico : t* = {fmt(t_peak)} d, Qmax = {fmt(q_peak)} m3/s")
    print(f"  Grado 2: t* = {fmt(t_peak2)} d, Qmax = {fmt(q_peak2)} m3/s")
    print(f"  Diferencia de instante: {abs(t_peak - t_peak2) * 24:.2f} h")
    print(f"  Diferencia de caudal  : {abs(q_peak - q_peak2):.2f} m3/s")

    print("\nTipo de cálculo:")
    print("  Cúbico : t* está en [0,3]  -> INTERPOLACIÓN")
    print("  Grado 2: t* está en [1,3]  -> INTERPOLACIÓN")

    # ------------------------------------------------------------------
    # Guardar resultados
    # ------------------------------------------------------------------
    filas = []
    for t, q in zip(S, ys):
        filas.append([t, f"{q:.2f}", f"{t**3}", f"{t**2}", t, 1, f"{q:.2f}"])
    save_csv(
        "p2_vandermonde.csv",
        ["t [d]", "Q [m3/s]", "t^3", "t^2", "t", "1", "B"],
        filas,
    )

    resumen = [
        ["a3", f"{a3:.6f}"],
        ["a2", f"{a2:.6f}"],
        ["a1", f"{a1:.6f}"],
        ["a0", f"{a0:.6f}"],
        ["P3(2.5) Vandermonde [m3/s]", fmt(val_vander)],
        ["P3(2.5) Lagrange [m3/s]", fmt(val_lagrange)],
        ["Raíz física t* [d]", fmt(t_peak)],
        ["Caudal máximo P3(t*) [m3/s]", fmt(q_peak)],
        ["Fecha y hora peak cúbico", fecha_desde_t(t_peak)],
        ["P2(t) = a t^2 + b t + c", f"{c2:.6f} t^2 + {b2c:.6f} t + {a2c:.6f}"],
        ["t* grado 2 [d]", fmt(t_peak2)],
        ["Caudal máximo grado 2 [m3/s]", fmt(q_peak2)],
        ["Fecha y hora peak grado 2", fecha_desde_t(t_peak2)],
        ["Diferencia de instante [h]", fmt(abs(t_peak - t_peak2) * 24)],
        ["Diferencia de caudal [m3/s]", fmt(abs(q_peak - q_peak2))],
    ]
    save_md("p2_resumen.md", ["Cantidad", "Valor"], resumen)
    print("\nResultados guardados en results/p2_vandermonde.csv y results/p2_resumen.md")


if __name__ == "__main__":
    main()
