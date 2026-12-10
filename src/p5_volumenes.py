"""Pregunta 5 - Metros cúbicos llovidos sobre Talca y análisis crítico.

Laboratorio 4 - Cálculo Numérico.
Ejecutar:  python src/p5_volumenes.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from utils import (  # noqa: E402
    fmt,
    load_lluvia,
    newton_eval,
    save_md,
)

SUPERFICIE_TALCA_M2 = 232.0e6  # 232 km2
PISCINA_M3 = 2_500.0
S = [39, 42, 45, 51, 54]


def main() -> None:
    lluvia, _ = load_lluvia()

    print("PREGUNTA 5 - VOLÚMENES LLÓVIDOS SOBRE TALCA")

    # ------------------------------------------------------------------
    # 1) Volumen total caído sobre Talca en los 4 días
    # ------------------------------------------------------------------
    p96 = lluvia[96]
    volumen = p96 / 1000.0 * SUPERFICIE_TALCA_M2
    piscinas = volumen / PISCINA_M3

    print("\n1) Volumen total (P(96) = 155,8 mm, superficie 232 km2):")
    print("  1 mm = 0,001 m de altura de agua")
    print(f"  V = 0,1558 m * 232.000.000 m2 = {fmt(volumen)} m3")
    print(f"  V = {fmt(volumen / 1e6)} Mm3")
    print(f"  Equivale a {fmt(piscinas)} piscinas olímpicas de 2.500 m3")

    # ------------------------------------------------------------------
    # 2) Lluvia del 23 y 24 de junio con P(48) estimado y real
    # ------------------------------------------------------------------
    p48_estimado, _, _ = newton_eval(S, [lluvia[t] for t in S], 48)
    p48_real = 82.4
    p24 = lluvia[24]
    p72 = lluvia[72]

    dia23_est = p48_estimado - p24
    dia24_est = p72 - p48_estimado
    dia23_real = p48_real - p24
    dia24_real = p72 - p48_real

    print("\n2) Lluvia diaria del 23 y 24 de junio:")
    print(f"  P(24) = {p24:.1f} mm,  P(72) = {p72:.1f} mm")
    print(f"  P(48) estimado = {fmt(p48_estimado)} mm")
    print(f"  P(48) real     = {fmt(p48_real)} mm")
    print("\n  Con P(48) estimado:")
    print(f"    23 de junio: P(48) - P(24) = {fmt(p48_estimado)} - {p24:.1f} = {fmt(dia23_est)} mm")
    print(f"    24 de junio: P(72) - P(48) = {p72:.1f} - {fmt(p48_estimado)} = {fmt(dia24_est)} mm")
    print("\n  Con P(48) real:")
    print(f"    23 de junio: P(48) - P(24) = {fmt(p48_real)} - {p24:.1f} = {fmt(dia23_real)} mm")
    print(f"    24 de junio: P(72) - P(48) = {p72:.1f} - {fmt(p48_real)} = {fmt(dia24_real)} mm")
    print("\n  Cambio (estimado - real):")
    print(f"    23 de junio: {fmt(dia23_est - dia23_real)} mm")
    print(f"    24 de junio: {fmt(dia24_est - dia24_real)} mm")

    # ------------------------------------------------------------------
    # Guardar resultados
    # ------------------------------------------------------------------
    resumen = [
        ["P(96) [mm]", f"{p96:.1f}"],
        ["Volumen total [m3]", fmt(volumen)],
        ["Volumen total [Mm3]", fmt(volumen / 1e6)],
        ["Piscinas olímpicas (2.500 m3)", fmt(piscinas)],
        ["P(48) estimado [mm]", fmt(p48_estimado)],
        ["P(48) real [mm]", fmt(p48_real)],
        ["Lluvia 23 jun con P(48) estimado [mm]", fmt(dia23_est)],
        ["Lluvia 24 jun con P(48) estimado [mm]", fmt(dia24_est)],
        ["Lluvia 23 jun con P(48) real [mm]", fmt(dia23_real)],
        ["Lluvia 24 jun con P(48) real [mm]", fmt(dia24_real)],
        ["Cambio 23 jun (est - real) [mm]", fmt(dia23_est - dia23_real)],
        ["Cambio 24 jun (est - real) [mm]", fmt(dia24_est - dia24_real)],
    ]
    save_md("p5_resumen.md", ["Cantidad", "Valor"], resumen)
    print("\nResultados guardados en results/p5_resumen.md")


if __name__ == "__main__":
    main()
