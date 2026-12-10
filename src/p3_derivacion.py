"""Pregunta 3 - Tasas de variación (diferenciación numérica de 3 puntos).

Laboratorio 4 - Cálculo Numérico.
Ejecutar:  python src/p3_derivacion.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from utils import (  # noqa: E402
    central_3point,
    fmt,
    load_caudal,
    load_lluvia,
    save_csv,
    save_md,
)

SUPERFICIE_TALCA_M2 = 232.0e6  # 232 km2


def main() -> None:
    lluvia, extra = load_lluvia()
    caudal = load_caudal()

    print("PREGUNTA 3 - DIFERENCIACIÓN NUMÉRICA")
    print("Fórmula central de 3 puntos: f'(t) = [f(t+h) - f(t-h)] / (2h)")

    # ------------------------------------------------------------------
    # 1) Intensidad de lluvia P'(t) con h = 3 h
    # ------------------------------------------------------------------
    ts_lluvia = sorted(lluvia)
    ys_lluvia = [lluvia[t] for t in ts_lluvia]
    instantes = [6, 18, 30, 54, 78]

    print("\n1) P'(t) con h = 3 h:")
    resultados_p = []
    for t in instantes:
        valor = central_3point(ts_lluvia, ys_lluvia, t, 3.0)
        resultados_p.append((t, valor))
        print(
            f"  P'({t:>2}) = [P({t+3}) - P({t-3})] / 6 "
            f"= [{lluvia[t+3]:.1f} - {lluvia[t-3]:.1f}] / 6 = {fmt(valor)} mm/h"
        )

    t_max, i_max = max(resultados_p, key=lambda par: par[1])
    print(f"\n  Intensidad máxima: {fmt(i_max)} mm/h en t = {t_max} h (25 jun 06:00).")

    # ------------------------------------------------------------------
    # 2) P'(78) con h = 1 h usando los datos adicionales
    # ------------------------------------------------------------------
    p78_h1 = (extra[79] - extra[77]) / 2.0
    p78_h3 = dict(resultados_p)[78]
    print("\n2) P'(78) con h = 1 h:")
    print(
        f"  P'(78) = [P(79) - P(77)] / 2 "
        f"= [{extra[79]:.1f} - {extra[77]:.1f}] / 2 = {fmt(p78_h1)} mm/h"
    )
    print(f"  Con h = 3 h se obtuvo {fmt(p78_h3)} mm/h.")
    print(f"  Diferencia = {fmt(abs(p78_h3 - p78_h1))} mm/h.")

    # ------------------------------------------------------------------
    # 3) Conversión de la mayor intensidad a m3/h sobre Talca
    # ------------------------------------------------------------------
    volumen_hora = i_max / 1000.0 * SUPERFICIE_TALCA_M2
    print("\n3) Conversión de la mayor intensidad (4,5 mm/h) sobre Talca:")
    print("  4,5 mm/h = 4,5 L/(m2 h) = 0,0045 m/h")
    print(f"  V/t = 0,0045 m/h * 232.000.000 m2 = {fmt(volumen_hora)} m3/h")
    print(f"  = {fmt(volumen_hora / 1e6)} millones de m3/h")

    # ------------------------------------------------------------------
    # 4) Q'(t) del río Maule con h = 1 día
    # ------------------------------------------------------------------
    print("\n4) Q'(t) del Maule con h = 1 día:")
    resultados_q = []
    for t in range(1, 8):
        valor = (caudal[t + 1] - caudal[t - 1]) / 2.0
        resultados_q.append((t, valor))
        print(
            f"  Q'({t}) = [Q({t+1}) - Q({t-1})] / 2 "
            f"= [{caudal[t+1]:.2f} - {caudal[t-1]:.2f}] / 2 = {fmt(valor)} (m3/s)/día"
        )

    sube = max(resultados_q, key=lambda par: par[1])
    baja = min(resultados_q, key=lambda par: par[1])
    print(f"\n  Subió más rápido: t = {sube[0]} d ({fmt(sube[1])} (m3/s)/día).")
    print(f"  Bajó más rápido : t = {baja[0]} d ({fmt(baja[1])} (m3/s)/día).")

    cambio = [
        (resultados_q[i][0], resultados_q[i + 1][0])
        for i in range(len(resultados_q) - 1)
        if resultados_q[i][1] * resultados_q[i + 1][1] < 0
    ]
    for a, b in cambio:
        print(f"  Q' cambia de signo entre t = {a} y t = {b}.")

    # ------------------------------------------------------------------
    # Guardar resultados
    # ------------------------------------------------------------------
    save_csv(
        "p3_tabla_P.csv",
        ["t [h]", "P [mm]", "P'(t) [mm/h]"],
        [[t, f"{lluvia[t]:.1f}", fmt(v)] for t, v in resultados_p],
    )
    save_csv(
        "p3_tabla_Q.csv",
        ["t [d]", "Q [m3/s]", "Q'(t) [(m3/s)/día]"],
        [[t, f"{caudal[t]:.2f}", fmt(v)] for t, v in resultados_q],
    )
    resumen = [
        ["P'(6) [mm/h]", fmt(dict(resultados_p)[6])],
        ["P'(18) [mm/h]", fmt(dict(resultados_p)[18])],
        ["P'(30) [mm/h]", fmt(dict(resultados_p)[30])],
        ["P'(54) [mm/h]", fmt(dict(resultados_p)[54])],
        ["P'(78) h=3 [mm/h]", fmt(p78_h3)],
        ["P'(78) h=1 [mm/h]", fmt(p78_h1)],
        ["Intensidad máxima [mm/h]", fmt(i_max)],
        ["Instante de intensidad máxima [h]", str(t_max)],
        ["Caudal sobre Talca a intensidad máxima [m3/h]", fmt(volumen_hora)],
        ["Día que subió más rápido", f"t = {sube[0]} d"],
        ["Q' máximo [(m3/s)/día]", fmt(sube[1])],
        ["Día que bajó más rápido", f"t = {baja[0]} d"],
        ["Q' mínimo [(m3/s)/día]", fmt(baja[1])],
        ["Cambio de signo de Q'", f"entre t = {cambio[0][0]} y t = {cambio[0][1]} d"],
    ]
    save_md("p3_resumen.md", ["Cantidad", "Valor"], resumen)
    print("\nResultados guardados en results/p3_tabla_P.csv, results/p3_tabla_Q.csv y results/p3_resumen.md")


if __name__ == "__main__":
    main()
