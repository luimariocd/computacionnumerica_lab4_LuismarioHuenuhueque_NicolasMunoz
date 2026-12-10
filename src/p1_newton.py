"""Pregunta 1 - Recuperar el dato perdido con interpolación de Newton.

Laboratorio 4 - Cálculo Numérico.
Ejecutar:  python src/p1_newton.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from utils import (  # noqa: E402
    divided_diff_table,
    fmt,
    load_lluvia,
    newton_eval,
    save_csv,
    save_md,
)

T_PERDIDO = 48
S = [39, 42, 45, 51, 54]


def main() -> None:
    lluvia, _ = load_lluvia()
    ys = [lluvia[t] for t in S]

    # ------------------------------------------------------------------
    # 1) Tabla de diferencias divididas hasta orden 4
    # ------------------------------------------------------------------
    T = divided_diff_table(S, ys)
    n = len(S)

    print("PREGUNTA 1 - INTERPOLACIÓN DE NEWTON")
    print("\nNodos y valores:")
    for t, p in zip(S, ys):
        print(f"  t = {t:>3} h -> P = {p:6.2f} mm")

    print("\nTabla de diferencias divididas:")
    print("  i   x_i     f[xi]      f[xi,xi+1]   f[..xi+2]    f[..xi+3]    f[..xi+4]")
    for i in range(n):
        fila = f"  {i}  {S[i]:>4}  " + "  ".join(
            f"{T[i][j]:>11.7f}" for j in range(n - i)
        )
        print(fila)

    # ------------------------------------------------------------------
    # 2) ¿Está t = 48 más cerca de x0 = 39 o de x4 = 54?
    # ------------------------------------------------------------------
    dist_izq = abs(T_PERDIDO - S[0])
    dist_der = abs(T_PERDIDO - S[-1])
    print(f"\nDistancia a x0 = {S[0]}: {dist_izq} h")
    print(f"Distancia a x4 = {S[-1]}: {dist_der} h")
    print("=> Conviene la fórmula regresiva (desde x4 = 54).")

    # Fórmula progresiva (desde x0 = 39)
    p48_prog, _, term_prog = newton_eval(S, ys, T_PERDIDO)
    # Fórmula regresiva (desde x4 = 54)
    p48_reg, _, term_reg = newton_eval(S[::-1], ys[::-1], T_PERDIDO)

    print("\nFórmula progresiva (x0 = 39):")
    print(
        "  N(t) = 74.4 + 0.9(t-39) - 0.0777778(t-39)(t-42)"
        " + 0.0212963(t-39)(t-42)(t-45)"
        " - 0.0023868(t-39)(t-42)(t-45)(t-51)"
    )
    print("  Términos en t = 48: " + " + ".join(fmt(x) for x in term_prog))
    print(f"  P(48) = {fmt(p48_prog)} mm")

    print("\nFórmula regresiva (x4 = 54):")
    print(
        "  N(t) = 96.8 + 2.0666667(t-54) + 0.0037037(t-54)(t-51)"
        " - 0.0145062(t-54)(t-51)(t-45)"
        " - 0.0023868(t-54)(t-51)(t-45)(t-42)"
    )
    print("  Términos en t = 48: " + " + ".join(fmt(x) for x in term_reg))
    print(f"  P(48) = {fmt(p48_reg)} mm")

    diferencia = abs(p48_prog - p48_reg)
    print(
        f"\nDiferencia entre ambas fórmulas: {diferencia:.3e} mm "
        "(es el mismo polinomio interpolador)."
    )

    # ------------------------------------------------------------------
    # 3) Error estimado agregando el nodo t = 57
    # ------------------------------------------------------------------
    S6 = S + [57]
    ys6 = ys + [lluvia[57]]
    T6 = divided_diff_table(S6, ys6)
    coef5 = T6[0][5]
    producto = 1.0
    for xi in S:
        producto *= T_PERDIDO - xi
    error_estimado = coef5 * producto

    print("\nError estimado con el nodo adicional t = 57:")
    print(f"  f[x0,...,x5] = {coef5:.10f}")
    print(f"  (t-x0)(t-x1)(t-x2)(t-x3)(t-x4) = {producto:.4f}")
    print(f"  Error estimado = {fmt(error_estimado)} mm")

    # ------------------------------------------------------------------
    # 4) Error real con el dato recuperado P(48) = 82,4 mm
    # ------------------------------------------------------------------
    real = 82.4
    error_abs = abs(p48_reg - real)
    error_rel = error_abs / real * 100.0
    error_firmado = p48_reg - real

    print("\nComparación con el dato real P(48) = 82,4 mm:")
    print(f"  Error absoluto = {fmt(error_abs)} mm")
    print(f"  Error relativo = {fmt(error_rel)} %")
    print(f"  Error firmado (estimado - real) = {fmt(error_firmado)} mm")
    print(
        "  Error estimado en el inciso 3 = "
        f"{fmt(error_estimado)} mm (mismo signo y magnitud similar)."
    )

    # ------------------------------------------------------------------
    # Guardar resultados
    # ------------------------------------------------------------------
    header = [
        "i",
        "x_i [h]",
        "f[xi]",
        "f[xi,xi+1]",
        "f[xi,xi+1,xi+2]",
        "f[..xi+3]",
        "f[..xi+4]",
    ]
    filas = []
    for i in range(n):
        fila = [i, S[i]] + [f"{T[i][j]:.10f}" for j in range(n - i)]
        fila += [""] * (n - (n - i))
        filas.append(fila)
    save_csv("p1_diferencias_divididas.csv", header, filas)

    resumen = [
        ["P(48) progresiva [mm]", fmt(p48_prog)],
        ["P(48) regresiva [mm]", fmt(p48_reg)],
        ["f[x0..x5]", f"{coef5:.10f}"],
        ["Producto (t-x0)...(t-x4)", fmt(producto)],
        ["Error estimado [mm]", fmt(error_estimado)],
        ["P(48) real [mm]", fmt(real)],
        ["Error absoluto real [mm]", fmt(error_abs)],
        ["Error relativo real [%]", fmt(error_rel)],
        ["Error firmado (est-real) [mm]", fmt(error_firmado)],
    ]
    save_md("p1_resumen.md", ["Cantidad", "Valor"], resumen)
    print("\nResultados guardados en results/p1_diferencias_divididas.csv y results/p1_resumen.md")


if __name__ == "__main__":
    main()
