"""Pregunta 4 - Volumen evacuado por el Maule (Newton-Cotes por tramos).

Laboratorio 4 - Cálculo Numérico.
Ejecutar:  python src/p4_integracion.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from utils import fmt, load_caudal, save_csv, save_md  # noqa: E402

H_DIAS = 1.0
SEGUNDOS_POR_DIA = 86_400.0
CAUDAL_BASE = 268.15  # m3/s, caudal sin temporal
CAPACIDAD_COLBUN = 1_544.0  # Mm3


def a_mm3(integral_m3s_dia: float) -> float:
    """Convierte (m3/s)*día a millones de m3 (Mm3)."""
    return integral_m3s_dia * SEGUNDOS_POR_DIA / 1e6


def trapecio(f: list[float], h: float) -> float:
    return h * (f[0] / 2.0 + sum(f[1:-1]) + f[-1] / 2.0)


def simpson_13(f: list[float], h: float) -> tuple[float, list[float]]:
    bloques = []
    for k in range(0, len(f) - 2, 2):
        bloques.append(h / 3.0 * (f[k] + 4.0 * f[k + 1] + f[k + 2]))
    return sum(bloques), bloques


def simpson_38(f: list[float], h: float) -> tuple[float, list[float]]:
    bloques = []
    for k in range(0, len(f) - 3, 3):
        bloques.append(
            3.0 * h / 8.0 * (f[k] + 3.0 * f[k + 1] + 3.0 * f[k + 2] + f[k + 3])
        )
    return sum(bloques), bloques


def newton_cotes_n4(f: list[float], h: float) -> tuple[float, list[float]]:
    """Fórmula cerrada de Newton-Cotes con n = 4 (regla de Boole)."""
    bloques = []
    for k in range(0, len(f) - 4, 4):
        bloques.append(
            2.0 * h / 45.0
            * (7.0 * f[k] + 32.0 * f[k + 1] + 12.0 * f[k + 2]
               + 32.0 * f[k + 3] + 7.0 * f[k + 4])
        )
    return sum(bloques), bloques


def main() -> None:
    caudal = load_caudal()
    ts = list(range(0, 13))
    f = [caudal[t] for t in ts]

    print("PREGUNTA 4 - INTEGRACIÓN DE NEWTON-COTES POR TRAMOS")
    print("V = integral de Q(t) dt entre t = 0 y t = 12 días, h = 1 día = 86.400 s")
    print("\nNodos usados:")
    for t, q in zip(ts, f):
        print(f"  t = {t:>2} d -> Q = {q:8.2f} m3/s")

    resultados: list[tuple[str, float, float]] = []

    # ------------------------------------------------------------------
    # 1) Trapecio en 12 tramos
    # ------------------------------------------------------------------
    I_trap = trapecio(f, H_DIAS)
    V_trap = a_mm3(I_trap)
    resultados.append(("Trapecio (12 tramos)", I_trap, V_trap))
    print("\n1) Trapecio (12 tramos):")
    print(
        f"  I = h [f0/2 + f1 + ... + f11 + f12/2] = {fmt(I_trap)} (m3/s)*día"
    )
    print(f"  V = I * 86.400 s/día = {fmt(V_trap)} Mm3")

    # ------------------------------------------------------------------
    # 2) Simpson 1/3 en 6 bloques de 2 tramos
    # ------------------------------------------------------------------
    I_s13, bloques_s13 = simpson_13(f, H_DIAS)
    V_s13 = a_mm3(I_s13)
    resultados.append(("Simpson 1/3 (6 bloques)", I_s13, V_s13))
    print("\n2) Simpson 1/3 en 6 bloques de 2 tramos:")
    for k, val in zip(range(0, 12, 2), bloques_s13):
        print(f"  [{k:>2},{k+2:>2}] -> {fmt(val)} (m3/s)*día")
    print(f"  I = {fmt(I_s13)} (m3/s)*día -> V = {fmt(V_s13)} Mm3")

    # ------------------------------------------------------------------
    # 3) Simpson 3/8 en 4 bloques de 3 tramos
    # ------------------------------------------------------------------
    I_s38, bloques_s38 = simpson_38(f, H_DIAS)
    V_s38 = a_mm3(I_s38)
    resultados.append(("Simpson 3/8 (4 bloques)", I_s38, V_s38))
    print("\n3) Simpson 3/8 en 4 bloques de 3 tramos:")
    for k, val in zip(range(0, 12, 3), bloques_s38):
        print(f"  [{k:>2},{k+3:>2}] -> {fmt(val)} (m3/s)*día")
    print(f"  I = {fmt(I_s38)} (m3/s)*día -> V = {fmt(V_s38)} Mm3")

    # ------------------------------------------------------------------
    # 4) Newton-Cotes cerrada n = 4 en 3 bloques de 4 tramos
    # ------------------------------------------------------------------
    I_nc4, bloques_nc4 = newton_cotes_n4(f, H_DIAS)
    V_nc4 = a_mm3(I_nc4)
    resultados.append(("Newton-Cotes n=4 (3 bloques)", I_nc4, V_nc4))
    print("\n4) Newton-Cotes cerrada n = 4 (Boole) en 3 bloques de 4 tramos:")
    for k, val in zip(range(0, 12, 4), bloques_nc4):
        print(f"  [{k:>2},{k+4:>2}] -> {fmt(val)} (m3/s)*día")
    print(f"  I = {fmt(I_nc4)} (m3/s)*día -> V = {fmt(V_nc4)} Mm3")

    # ------------------------------------------------------------------
    # 5) Exceso respecto de la situación sin temporal
    # ------------------------------------------------------------------
    V_base = CAUDAL_BASE * 12.0 * SEGUNDOS_POR_DIA / 1e6
    exceso = V_s13 - V_base
    porcentaje = exceso / CAPACIDAD_COLBUN * 100.0

    print("\n5) Exceso respecto del caudal base sin temporal:")
    print(f"  V_base = 268,15 m3/s * 12 d * 86.400 s/d = {fmt(V_base)} Mm3")
    print(f"  V_Simpson13 - V_base = {fmt(V_s13)} - {fmt(V_base)} = {fmt(exceso)} Mm3")
    print(
        f"  Exceso / capacidad Colbún = {fmt(exceso)} / 1.544 Mm3 "
        f"= {fmt(porcentaje)} %"
    )

    print("\nResumen de volúmenes:")
    for nombre, I, V in resultados:
        print(f"  {nombre:<30} I = {fmt(I):>12} (m3/s)*d  V = {fmt(V):>12} Mm3")

    # ------------------------------------------------------------------
    # Guardar resultados
    # ------------------------------------------------------------------
    save_csv(
        "p4_volumenes.csv",
        ["Método", "Integral [(m3/s)*día]", "Volumen [Mm3]"],
        [[nombre, fmt(I), fmt(V)] for nombre, I, V in resultados],
    )
    resumen = [
        ["Trapecio [Mm3]", fmt(V_trap)],
        ["Simpson 1/3 [Mm3]", fmt(V_s13)],
        ["Simpson 3/8 [Mm3]", fmt(V_s38)],
        ["Newton-Cotes n=4 [Mm3]", fmt(V_nc4)],
        ["Volumen base sin temporal [Mm3]", fmt(V_base)],
        ["Exceso (Simpson 1/3 - base) [Mm3]", fmt(exceso)],
        ["Capacidad embalse Colbún [Mm3]", fmt(CAPACIDAD_COLBUN)],
        ["Exceso como % de Colbún [%]", fmt(porcentaje)],
    ]
    save_md("p4_resumen.md", ["Cantidad", "Valor"], resumen)
    print("\nResultados guardados en results/p4_volumenes.csv y results/p4_resumen.md")


if __name__ == "__main__":
    main()
