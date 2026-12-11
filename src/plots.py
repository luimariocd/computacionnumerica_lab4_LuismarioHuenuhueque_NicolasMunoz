"""Genera gráficos SVG de los resultados (sin dependencias externas).

Laboratorio 4 - Cálculo Numérico.
Ejecutar:  python src/plots.py
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from utils import (  # noqa: E402
    FIGURES_DIR,
    central_3point,
    load_caudal,
    load_lluvia,
    newton_eval,
)


def _nice_step(span: float, objetivo: int = 8) -> float:
    """Paso 'redondo' (1, 2, 2.5, 5 o 10 por potencia de 10)."""
    if span <= 0:
        return 1.0
    bruto = span / objetivo
    exponente = math.floor(math.log10(bruto))
    base = 10.0**exponente
    for multiplo in (1.0, 2.0, 2.5, 5.0, 10.0):
        if bruto <= multiplo * base:
            return multiplo * base
    return 10.0 * base


def _ticks(lo: float, hi: float, objetivo: int = 8) -> list[float]:
    paso = _nice_step(hi - lo, objetivo)
    inicio = math.floor(lo / paso) * paso
    valores: list[float] = []
    v = inicio
    while v <= hi + paso * 0.999:
        valores.append(round(v, 10))
        v += paso
    return valores


def svg_chart(
    path: Path,
    puntos: list[tuple[float, float]],
    titulo: str,
    xlabel: str,
    ylabel: str,
    extra: list[tuple[float, float, str]] | None = None,
    rellenar: bool = False,
    ancho: int = 760,
    alto: int = 440,
) -> None:
    ml, mr, mt, mb = 80, 30, 55, 60
    pw, ph = ancho - ml - mr, alto - mt - mb

    xs = [p[0] for p in puntos]
    ys = [p[1] for p in puntos]
    x_lo, x_hi = min(xs), max(xs)
    y_lo, y_hi = min(ys), max(ys)
    if x_hi == x_lo:
        x_hi += 1
    if y_hi == y_lo:
        y_hi += 1

    xticks = _ticks(x_lo, x_hi, 8)
    # La lluvia y los caudales no son negativos: el eje y parte en 0.
    y_base = 0.0 if y_lo >= 0 else y_lo - (y_hi - y_lo) * 0.08
    y_tope = y_hi + (y_hi - y_lo) * 0.08
    yticks = _ticks(y_base, y_tope, 8)

    xmin = min(x_lo, xticks[0])
    xmax = max(x_hi, xticks[-1])
    ymin = min(y_base, yticks[0])
    ymax = max(y_tope, yticks[-1])

    def X(x: float) -> float:
        return ml + (x - xmin) / (xmax - xmin) * pw

    def Y(y: float) -> float:
        return mt + (1 - (y - ymin) / (ymax - ymin)) * ph

    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{ancho}" height="{alto}" '
        f'viewBox="0 0 {ancho} {alto}" font-family="Arial, Helvetica, sans-serif">',
        f'<rect width="{ancho}" height="{alto}" fill="#ffffff"/>',
        f'<text x="{ancho/2}" y="28" text-anchor="middle" font-size="18" '
        f'font-weight="bold" fill="#1f2937">{titulo}</text>',
    ]

    # Grilla y marcas
    for x in xticks:
        px = X(x)
        partes.append(
            f'<line x1="{px:.1f}" y1="{mt}" x2="{px:.1f}" y2="{mt+ph}" '
            f'stroke="#e5e7eb" stroke-width="1"/>'
        )
        partes.append(
            f'<text x="{px:.1f}" y="{mt+ph+20}" text-anchor="middle" '
            f'font-size="12" fill="#374151">{x:g}</text>'
        )
    for y in yticks:
        py = Y(y)
        partes.append(
            f'<line x1="{ml}" y1="{py:.1f}" x2="{ml+pw}" y2="{py:.1f}" '
            f'stroke="#e5e7eb" stroke-width="1"/>'
        )
        partes.append(
            f'<text x="{ml-10}" y="{py+4:.1f}" text-anchor="end" '
            f'font-size="12" fill="#374151">{y:g}</text>'
        )

    # Área bajo la curva (opcional)
    if rellenar:
        base = Y(max(ymin, 0.0))
        area = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in puntos)
        partes.append(
            f'<polygon points="{X(puntos[0][0]):.1f},{base:.1f} {area} '
            f'{X(puntos[-1][0]):.1f},{base:.1f}" fill="#93c5fd" opacity="0.45"/>'
        )

    # Ejes
    partes.append(
        f'<line x1="{ml}" y1="{mt}" x2="{ml}" y2="{mt+ph}" stroke="#111827" stroke-width="1.5"/>'
    )
    partes.append(
        f'<line x1="{ml}" y1="{mt+ph}" x2="{ml+pw}" y2="{mt+ph}" stroke="#111827" stroke-width="1.5"/>'
    )
    partes.append(
        f'<text x="{ml+pw/2}" y="{alto-15}" text-anchor="middle" font-size="14" '
        f'fill="#111827">{xlabel}</text>'
    )
    partes.append(
        f'<text x="20" y="{mt+ph/2}" text-anchor="middle" font-size="14" '
        f'fill="#111827" transform="rotate(-90 20 {mt+ph/2})">{ylabel}</text>'
    )

    # Serie
    coords = " ".join(f"{X(x):.1f},{Y(y):.1f}" for x, y in puntos)
    partes.append(
        f'<polyline points="{coords}" fill="none" stroke="#2563eb" stroke-width="2.5"/>'
    )
    for x, y in puntos:
        partes.append(
            f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3.5" fill="#2563eb"/>'
        )

    # Puntos destacados
    if extra:
        for x, y, etiqueta in extra:
            partes.append(
                f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="6" fill="#dc2626"/>'
            )
            partes.append(
                f'<text x="{X(x)+9:.1f}" y="{Y(y)-9:.1f}" font-size="12" '
                f'fill="#dc2626">{etiqueta}</text>'
            )

    partes.append("</svg>")
    path.write_text("\n".join(partes), encoding="utf-8")


def main() -> None:
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    lluvia, _ = load_lluvia()
    caudal = load_caudal()

    # P1: lluvia acumulada y dato reconstruido
    puntos = sorted(lluvia.items())
    p48, _, _ = newton_eval(
        [39, 42, 45, 51, 54],
        [lluvia[t] for t in (39, 42, 45, 51, 54)],
        48,
    )
    svg_chart(
        FIGURES_DIR / "p1_lluvia_talca.svg",
        [(float(t), p) for t, p in puntos],
        "P1 - Lluvia acumulada en Talca (22 al 26 de junio de 2023)",
        "t [h] desde el 22 jun 00:00",
        "P(t) [mm]",
        extra=[(48.0, p48, f"P(48) = {p48:.2f} mm")],
    )

    # P2: caudal y peak
    puntos2 = sorted(caudal.items())
    svg_chart(
        FIGURES_DIR / "p2_caudal_maule.svg",
        [(float(t), q) for t, q in puntos2],
        "P2 - Caudal medio diario del río Maule",
        "t [días] desde el 22 de junio",
        "Q(t) [m3/s]",
        extra=[(2.4419, 5764.2986, "peak ~ 24 jun 10:36")],
    )

    # P3: intensidad de lluvia
    ts = sorted(lluvia)
    ys = [lluvia[t] for t in ts]
    instantes = [6, 18, 30, 54, 78]
    svg_chart(
        FIGURES_DIR / "p3_intensidad_lluvia.svg",
        [(t, central_3point(ts, ys, t, 3.0)) for t in instantes],
        "P3 - Intensidad de lluvia P'(t) con h = 3 h",
        "t [h]",
        "P'(t) [mm/h]",
        extra=[(78.0, 4.5, "máx. 4,5 mm/h")],
    )

    # P4: caudal integrado de 0 a 12 días
    puntos4 = [(float(t), caudal[t]) for t in range(0, 13)]
    svg_chart(
        FIGURES_DIR / "p4_caudal_integracion.svg",
        puntos4,
        "P4 - Caudal del Maule integrado entre t = 0 y t = 12 días",
        "t [días]",
        "Q(t) [m3/s]",
        rellenar=True,
    )

    print("Gráficos guardados en results/figures/")


if __name__ == "__main__":
    main()
