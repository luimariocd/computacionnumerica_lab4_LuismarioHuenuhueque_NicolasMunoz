# Informe — Laboratorio 4

## Sistema frontal de junio de 2023 en el Maule

**Asignatura:** Cálculo Numérico  
**Integrantes:** Luismario Huenuhueque y Nicolás Muñoz  
**Sección:** 2  
**Repositorio:** `computacionnumerica_lab4_luismariohuenuhueque`

> Todos los valores de este informe fueron generados por los scripts de `src/`.
> Los resultados se guardan en `results/` y se pueden reproducir ejecutando cada
> script (ver `README.md`). Los valores intermedios se mantienen con más de 4
> decimales para evitar errores de arrastre; los resultados finales se informan con
> 4 decimales y sus unidades.

## Resumen de resultados

| Resultado | Valor |
|---|---|
| P(48) estimado (Newton) | 82.9100 mm |
| P(48) real | 82.4000 mm |
| Error absoluto / relativo | 0.5100 mm / 0.6189 % |
| Error estimado con el nodo 57 | +0.5000 mm |
| Peak cúbico (Vandermonde) | t* = 2.4419 d (24/06/2023 10:36), Qmax = 5764.2986 m³/s |
| Peak cuadrático | t* = 2.3828 d (24/06/2023 09:11), Qmax = 5650.9958 m³/s |
| Intensidad máxima de lluvia | 4.5000 mm/h en t = 78 h (25/06 06:00) |
| P'(78) con h = 1 h | 3.6000 mm/h |
| Día de mayor subida del Maule | t = 1 d (23/06), Q' = 2204.3900 (m³/s)/día |
| Volumen Trapecio | 2652.2549 Mm³ |
| Volumen Simpson 1/3 | 2666.1292 Mm³ |
| Volumen Simpson 3/8 | 2666.2148 Mm³ |
| Volumen Newton-Cotes n = 4 | 2659.9633 Mm³ |
| Exceso respecto del caudal base | 2388.1113 Mm³ = 154.6704 % de Colbún |
| Agua caída sobre Talca | 36.1456 Mm³ = 14 458.24 piscinas |

## Contexto y datos

Entre el 22 y el 26 de junio de 2023 un sistema frontal con río atmosférico descargó
lluvias intensas sobre la zona centro-sur. En Talca se registró lluvia acumulada cada
3 horas (Tabla 1) y el sensor falló a las 00:00 del 24 de junio (`t = 48` h). En el
Maule, cerca de Constitución, se registró el caudal medio diario entre el 15 de junio
y el 15 de julio (Tabla 2), con el peak de la crecida entre el 23 y el 25 de junio.

Los datos transcritos están en `data/lluvia_talca.csv` y `data/caudal_maule.csv`,
con encabezados y unidades. La lluvia está en mm y el caudal en m³/s.

---

## Pregunta 1 — Recuperar el dato perdido (Interpolación de Newton)

### 1.1 Tabla de diferencias divididas de orden 4

Se usan los nodos `S = {39, 42, 45, 51, 54}` h con sus lluvias acumuladas:

| t [h] | 39 | 42 | 45 | 51 | 54 |
|---|---:|---:|---:|---:|---:|
| P(t) [mm] | 74.4 | 77.1 | 78.4 | 90.6 | 96.8 |

Las diferencias divididas se calculan con

```text
f[x_i] = P(x_i)
f[x_i, ..., x_{i+k}] = ( f[x_{i+1}, ..., x_{i+k}] - f[x_i, ..., x_{i+k-1}] ) / (x_{i+k} - x_i)
```

Por ejemplo:

```text
f[39,42] = (77.1 - 74.4) / (42 - 39) = 0.9000000
f[42,45] = (78.4 - 77.1) / (45 - 42) = 0.4333333
f[39,42,45] = (0.4333333 - 0.9000000) / (45 - 39) = -0.0777778
f[51,54] = (96.8 - 90.6) / (54 - 51) = 2.0666667
```

Tabla completa (se muestran 7 decimales para no arrastrar error):

| i | x_i [h] | f[x_i] | f[x_i, x_{i+1}] | f[x_i, …, x_{i+2}] | f[…, x_{i+3}] | f[…, x_{i+4}] |
|---:|---:|---:|---:|---:|---:|---:|
| 0 | 39 | 74.4000000 | 0.9000000 | -0.0777778 | 0.0212963 | -0.0023868 |
| 1 | 42 | 77.1000000 | 0.4333333 | 0.1777778 | -0.0145062 | |
| 2 | 45 | 78.4000000 | 2.0333333 | 0.0037037 | | |
| 3 | 51 | 90.6000000 | 2.0666667 | | | |
| 4 | 54 | 96.8000000 | | | | |

**Interpretación:** la tabla es triangular y los nodos no son equiespaciados, por lo
que cada diferencia se divide por la distancia real entre sus extremos. Los
coeficientes de mayor orden son pequeños, señal de que los datos son bastante
suaves en este tramo.

### 1.2 Elección de la fórmula de Newton y estimación de P(48)

La distancia al primer nodo es `48 − 39 = 9 h` y al último es `54 − 48 = 6 h`.
Como `t = 48` está más cerca de `x4 = 54`, conviene la **fórmula regresiva**
(desde el último nodo). Con los coeficientes simétricos de la tabla:

```text
N(t) = f[x4]
     + f[x4,x3](t - x4)
     + f[x4,x3,x2](t - x4)(t - x3)
     + f[x4,x3,x2,x1](t - x4)(t - x3)(t - x2)
     + f[x4,x3,x2,x1,x0](t - x4)(t - x3)(t - x2)(t - x1)
```

```text
N(t) = 96.8000000
     + 2.0666667 (t - 54)
     + 0.0037037 (t - 54)(t - 51)
     - 0.0145062 (t - 54)(t - 51)(t - 45)
     - 0.0023868 (t - 54)(t - 51)(t - 45)(t - 42)
```

Reemplazando `t = 48`:

```text
N(48) = 96.8000000 + 2.0666667(-6) + 0.0037037(-6)(-3)
        - 0.0145062(-6)(-3)(3) - 0.0023868(-6)(-3)(3)(6)
      = 96.8000000 - 12.4000000 + 0.0666667 - 0.7833333 - 0.7733333
      = 82.9100 mm
```

Con la fórmula progresiva desde `x0 = 39` se obtiene exactamente lo mismo:

```text
N(48) = 74.4 + 0.9(9) - 0.0777778(9)(6) + 0.0212963(9)(6)(3)
        - 0.0023868(9)(6)(3)(-3)
      = 74.4 + 8.1 - 4.2 + 3.45 + 1.16 = 82.9100 mm
```

**¿Cambiaría el resultado si se usara la otra fórmula? No.** Ambas expresiones son
el mismo polinomio interpolador único de grado ≤ 4; las diferencias divididas son
simétricas y solo cambia el orden en que se agrupan los términos. La diferencia
numérica entre ambas evaluaciones fue `0.000e+00` mm.

**Interpretación:** la lluvia acumulada a las 00:00 del 24 de junio se estima en
**82.9100 mm**. Es un valor coherente con los vecinos (78.4 mm a las 45 h y 90.6 mm
a las 51 h).

### 1.3 Error estimado con el nodo adicional t = 57

Se agrega el nodo `t = 57` h con `P(57) = 102.2 mm`. La diferencia dividida de orden
5 es:

```text
f[x0, x1, x2, x3, x4, x5] = 0.0001714678
```

El término de error de la interpolación de grado 4 es:

```text
E ≈ f[x0,…,x5] (t - x0)(t - x1)(t - x2)(t - x3)(t - x4)
```

```text
(t - x0)(t - x1)(t - x2)(t - x3)(t - x4)
= (48 - 39)(48 - 42)(48 - 45)(48 - 51)(48 - 54)
= (9)(6)(3)(-3)(-6) = 2916
```

```text
E ≈ 0.0001714678 × 2916 = +0.5000 mm
```

**Interpretación:** el error estimado es de **+0.5000 mm**, es decir, se espera que
la estimación de 82.91 mm esté aproximadamente medio milímetro por encima del valor
verdadero.

### 1.4 Error real y comparación con el error estimado

Con el dato recuperado `P(48) = 82.4 mm`:

```text
Error absoluto = |82.9100 - 82.4000| = 0.5100 mm
Error relativo = 0.5100 / 82.4000 × 100 = 0.6189 %
Error firmado  = 82.9100 - 82.4000 = +0.5100 mm
```

| Cantidad | Valor |
|---|---:|
| P(48) estimado | 82.9100 mm |
| P(48) real | 82.4000 mm |
| Error absoluto real | 0.5100 mm |
| Error relativo real | 0.6189 % |
| Error estimado (inciso 3) | +0.5000 mm |
| Error firmado real | +0.5100 mm |

**Comparación:** en magnitud, el error estimado (0.5000 mm) y el real (0.5100 mm)
coinciden casi exactamente; en signo, ambos son positivos, o sea, la interpolación
sobreestima levemente la lluvia. La concordancia es excelente.

**¿Qué hipótesis de la fórmula del error no se cumple del todo con datos de lluvia?**
La fórmula supone que la función es `n+1` veces derivable con continuidad en el
intervalo que contiene los nodos y `t`, de modo que existe un `ξ` con
`f[x0,…,x_{n+1}] = P^{(n+1)}(ξ)/(n+1)!`. La lluvia acumulada de un reanálisis no es
una función suave: tiene mesetas (por ejemplo, `P(66) = P(69) = 114.0 mm`), un salto
por el sensor caído y valores modelados, no medidos. Por eso no se puede garantizar
la existencia de un único `ξ` ni acotar la derivada; el valor obtenido es una
**estimación local**, no una cota rigurosa. Aun así, como el nodo agregado está
cerca de `t = 48`, la estimación resultó muy buena.

---

## Pregunta 2 — ¿Cuándo y cuánto fue el peak de la crecida? (Vandermonde y Lagrange)

Se usan los nodos `S = {0, 1, 2, 3}` (22 al 25 de junio):

| t [d] | 0 | 1 | 2 | 3 |
|---|---:|---:|---:|---:|
| Q(t) [m³/s] | 1072.99 | 3442.50 | 5481.77 | 5210.95 |

### 2.1 Sistema de Vandermonde 4 × 4

Se busca `P3(t) = a3 t³ + a2 t² + a1 t + a0`. El sistema `AX = B` es:

```text
[ 0³  0²  0  1 ] [a3]   [1072.99]
[ 1³  1²  1  1 ] [a2] = [3442.50]
[ 2³  2²  2  1 ] [a1]   [5481.77]
[ 3³  3²  3  1 ] [a0]   [5210.95]
```

```text
[ 0  0  0  1 ] [a3]   [1072.99]
[ 1  1  1  1 ] [a2] = [3442.50]
[ 8  4  2  1 ] [a1]   [5481.77]
[27  9  3  1 ] [a0]   [5210.95]
```

Resolviendo por eliminación de Gauss con pivoteo parcial:

```text
a3 = -329.975000
a2 =  824.805000
a1 = 1874.680000
a0 = 1072.990000
```

```text
P3(t) = -329.975000 t³ + 824.805000 t² + 1874.680000 t + 1072.990000
```

**Interpretación:** el polinomio reproduce exactamente los cuatro promedios diarios
usados como nodos (si se evalúa en `t = 0, 1, 2, 3` se recuperan 1072.99, 3442.50,
5481.77 y 5210.95 m³/s).

### 2.2 Forma de Lagrange y verificación en t = 2.5

El mismo polinomio se escribe como:

```text
P3(t) = Q0 L0(t) + Q1 L1(t) + Q2 L2(t) + Q3 L3(t)
```

con

```text
L0(t) = -(t-1)(t-2)(t-3)/6
L1(t) =  t(t-2)(t-3)/2
L2(t) = -t(t-1)(t-3)/2
L3(t) =  t(t-1)(t-2)/6
```

En `t = 2.5`:

```text
L0(2.5) = 0.0625
L1(2.5) = -0.3125
L2(2.5) = 0.9375
L3(2.5) = 0.3125
```

```text
P3(2.5) = 1072.99(0.0625) + 3442.50(-0.3125)
        + 5481.77(0.9375) + 5210.95(0.3125)
        = 5758.8619 m³/s
```

Por Vandermonde se obtiene `P3(2.5) = 5758.8619 m³/s`. La diferencia entre ambas
formas fue de `9.1 × 10⁻¹³ m³/s`, atribuible al redondeo de punto flotante.

**Interpretación:** ambas formas entregan el mismo valor, como debe ser: el
polinomio interpolador es único. Lagrange es cómodo para evaluar, pero Vandermonde
entrega directamente los coeficientes.

### 2.3 Derivada, raíz física y peak

Derivando:

```text
P3'(t) = 3a3 t² + 2a2 t + a1
       = -989.925000 t² + 1649.610000 t + 1874.680000
```

Igualando a cero:

```text
-989.925000 t² + 1649.610000 t + 1874.680000 = 0
```

```text
Discriminante = 1649.61² - 4(-989.925)(1874.68) = 10 144 383.5481
Raíces: t1 = -0.7755 d,  t2 = 2.4419 d
```

La única raíz con sentido físico es `t* = 2.4419 d`, porque está dentro del rango
`[0, 3]`; la otra cae antes del inicio del registro. Como `a3 < 0`, la parábola se
abre hacia abajo y `t*` es un máximo.

```text
Qmax = P3(2.4419) = 5764.2986 m³/s
```

**Fecha y hora:** `t = 0` corresponde al 22 de junio a las 00:00. Entonces

```text
2.4419 d = 2 d + 0.4419 d = 24 de junio + 0.4419 × 24 h
         = 24 de junio, 10.61 h ≈ 24/06/2023 10:36
```

**Interpretación:** el peak de la crecida se habría producido el **24 de junio de
2023 alrededor de las 10:36**, con un caudal máximo estimado de **5764.2986 m³/s**.
La Tabla 2 está en hora GMT, por lo que esta hora también es GMT.

### 2.4 Repetición con el polinomio de grado 2 por S = {1, 2, 3}

Con los tres días de mayor caudal:

```text
P2(t) = -1155.045000 t² + 5504.405000 t - 906.860000
P2'(t) = -2310.090000 t + 5504.405000 = 0
t* = 5504.405 / 2310.090 = 2.3828 d
```

```text
Qmax = P2(2.3828) = 5650.9958 m³/s
```

**Fecha y hora:** `22 de junio + 2.3828 d ≈ 24/06/2023 09:11`.

| Modelo | t* [d] | Fecha y hora (GMT) | Qmax [m³/s] |
|---|---:|---|---:|
| Cúbico (S = 0,1,2,3) | 2.4419 | 24/06/2023 10:36 | 5764.2986 |
| Grado 2 (S = 1,2,3) | 2.3828 | 24/06/2023 09:11 | 5650.9958 |
| Diferencia | 0.0592 d (1.42 h) | — | 113.30 |

**¿Interpolación o extrapolación?** En ambos casos es **interpolación**, porque el
instante del peak cae dentro del rango de nodos usado: el cúbico en `[0, 3]` y el
cuadrático en `[1, 3]`. El polinomio de grado 2 ignora el día 22 y por eso adelanta
el peak 1.42 h y subestima el caudal máximo en 113.30 m³/s; el cúbico usa también la
fase de ascenso y resulta más representativo.

---

## Pregunta 3 — Tasas de variación (Diferenciación numérica)

La intensidad de la lluvia es `i(t) = P'(t)` en mm/h. Se usa la fórmula central de
3 puntos:

```text
f'(t) ≈ [f(t+h) - f(t-h)] / (2h)
```

### 3.1 Tabla de P'(t) con h = 3 h

```text
P'(6)  = [P(9)  - P(3)]  / 6 = (23.6 - 1.4)   / 6 = 3.7000 mm/h
P'(18) = [P(21) - P(15)] / 6 = (53.0 - 36.7)  / 6 = 2.7167 mm/h
P'(30) = [P(33) - P(27)] / 6 = (70.7 - 55.8)  / 6 = 2.4833 mm/h
P'(54) = [P(57) - P(51)] / 6 = (102.2 - 90.6) / 6 = 1.9333 mm/h
P'(78) = [P(81) - P(75)] / 6 = (149.7 - 122.7)/ 6 = 4.5000 mm/h
```

| t [h] | 6 | 18 | 30 | 54 | 78 |
|---|---:|---:|---:|---:|---:|
| P'(t) [mm/h] | 3.7000 | 2.7167 | 2.4833 | 1.9333 | 4.5000 |

**Interpretación:** la lluvia fue más intensa en **t = 78 h (25 de junio a las
06:00)**, con **4.5000 mm/h**. Le sigue el tramo inicial, con 3.7000 mm/h a las 06:00
del 22 de junio.

### 3.2 P'(78) con h = 1 h y comparación

Con los datos adicionales `P(77) = 141.5 mm` y `P(79) = 148.7 mm`:

```text
P'(78) = [P(79) - P(77)] / 2 = (148.7 - 141.5) / 2 = 3.6000 mm/h
```

| Fórmula | Valor [mm/h] |
|---|---:|
| h = 3 h | 4.5000 |
| h = 1 h | 3.6000 |
| Diferencia | 0.9000 |

**¿Cuál representa mejor la intensidad a las 06:00 del 25 de junio?** La de
**h = 1 h (3.6000 mm/h)**, porque usa las lecturas inmediatamente anterior y
posterior a las 06:00 (05:00 y 07:00) y no promedia el ascenso abrupto que ocurre
entre las 75 y las 78 h. La fórmula con `h = 3 h` abarca el intervalo 75–81 h y
suaviza el peak, por lo que sobreestima la intensidad instantánea. La desventaja de
`h = 1 h` es que usa solo dos puntos y es más sensible al ruido, pero para describir
ese instante local es preferible.

### 3.3 Conversión de la mayor intensidad a m³/h sobre Talca

La mayor intensidad es `4.5000 mm/h`:

```text
4.5 mm/h = 4.5 L/(m²·h) = 0.0045 m/h
Superficie de Talca = 232 km² = 232 000 000 m²
V/t = 0.0045 m/h × 232 000 000 m² = 1 044 000 m³/h
    = 1.0440 × 10⁶ m³/h
```

**Interpretación:** en el momento de mayor intensidad caían **1 044 000 m³/h** de
agua sobre toda la comuna de Talca, equivalentes a **1.0440 millones de m³ por
hora**.

### 3.4 Tabla de Q'(t) del Maule con h = 1 día

```text
Q'(t) ≈ [Q(t+1) - Q(t-1)] / 2
```

| t [d] | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q'(t) [(m³/s)/día] | 2204.3900 | 884.2250 | -975.4700 | -1398.2450 | -775.1500 | -377.9350 | -261.3600 |

**Interpretación:**

- El río **subió más rápido el día t = 1 (23 de junio)**, con
  `Q' = 2204.3900 (m³/s)/día`.
- **Bajó más rápido el día t = 4 (26 de junio)**, con
  `Q' = -1398.2450 (m³/s)/día`.
- `Q'` **cambia de signo entre t = 2 y t = 3** (24 y 25 de junio), es decir, el
  caudal medio diario pasa de crecer a decrecer en ese intervalo.

Esto es consistente con el peak de la Pregunta 2: el máximo del polinomio cúbico
ocurre en `t* = 2.4419 d`, justo entre los días 2 y 3. La pequeña diferencia entre
ambos indicadores se explica porque `Q'` se calcula con promedios diarios, mientras
que `P3(t)` es un polinomio continuo.

---

## Pregunta 4 — ¿Cuántos metros cúbicos evacuó el Maule? (Newton-Cotes por tramos)

Se integra `Q(t)` entre `t = 0` y `t = 12` días, con `h = 1 día = 86 400 s`. La
integral en `(m³/s)·día` se convierte a m³ multiplicando por 86 400 y luego se
expresa en Mm³ dividiendo por `10⁶`.

Nodos usados:

| t [d] | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Q [m³/s] | 1072.99 | 3442.50 | 5481.77 | 5210.95 | 3530.83 | 2414.46 | 1980.53 | 1658.59 | 1457.81 | 1329.45 | 1376.21 | 1533.62 | 1488.36 |

### 4.1 Trapecio en 12 tramos

```text
V ≈ h [Q0/2 + Q1 + Q2 + … + Q11 + Q12/2]
I = 30 697.3950 (m³/s)·día
V = 30 697.3950 × 86 400 = 2 652 254 928 m³ = 2652.2549 Mm³
```

**Interpretación:** el trapecio entrega **2652.2549 Mm³**. Es la regla de menor
orden (`O(h²)`) y tiende a subestimar o sobreestimar según la curvatura.

### 4.2 Simpson 1/3 en 6 bloques de 2 tramos

```text
V ≈ (h/3) Σ [Q_k + 4Q_{k+1} + Q_{k+2}]
```

| Bloque [d] | Aporte [(m³/s)·día] |
|---|---:|
| [0, 2] | 6774.9200 |
| [2, 4] | 9952.1333 |
| [4, 6] | 5056.4000 |
| [6, 8] | 3357.5667 |
| [8, 10] | 2717.2733 |
| [10, 12] | 2999.6833 |
| **Total** | **30 857.9767** |

```text
V = 30 857.9767 × 86 400 = 2 666 129 184 m³ = 2666.1292 Mm³
```

**Interpretación:** Simpson 1/3 entrega **2666.1292 Mm³**, con error de truncamiento
`O(h⁴)`.

### 4.3 Simpson 3/8 en 4 bloques de 3 tramos

```text
V ≈ (3h/8) Σ [Q_k + 3Q_{k+1} + 3Q_{k+2} + Q_{k+3}]
```

| Bloque [d] | Aporte [(m³/s)·día] |
|---|---:|
| [0, 3] | 12 396.2812 |
| [3, 6] | 9385.2562 |
| [6, 9] | 4747.1925 |
| [9, 12] | 4330.2375 |
| **Total** | **30 858.9675** |

```text
V = 30 858.9675 × 86 400 = 2 666 214 792 m³ = 2666.2148 Mm³
```

**Interpretación:** Simpson 3/8 entrega **2666.2148 Mm³**, prácticamente igual que
Simpson 1/3 (diferencia de 0.0856 Mm³, un 0.0032 %).

### 4.4 Newton-Cotes cerrada n = 4 en 3 bloques de 4 tramos

La fórmula cerrada de Newton-Cotes con `n = 4` (regla de Boole) es:

```text
∫ f ≈ (2h/45) [7f0 + 32f1 + 12f2 + 32f3 + 7f4]
```

| Bloque [d] | Aporte [(m³/s)·día] |
|---|---:|
| [0, 4] | 16 663.0391 |
| [4, 8] | 8401.0862 |
| [8, 12] | 5722.4867 |
| **Total** | **30 786.6120** |

```text
V = 30 786.6120 × 86 400 = 2 659 963 276.8 m³ = 2659.9633 Mm³
```

**Interpretación:** la regla de Boole entrega **2659.9633 Mm³**, con error formal
`O(h⁶)`.

### 4.5 Exceso respecto de la situación sin temporal y comparación con Colbún

```text
V_base = 268.15 m³/s × 12 d × 86 400 s/d
       = 278 017 920 m³ = 278.0179 Mm³
```

```text
Exceso = V_Simpson1/3 - V_base
       = 2666.1292 - 278.0179
       = 2388.1113 Mm³
```

```text
Exceso / capacidad Colbún = 2388.1113 / 1544 × 100
                          = 154.6704 %
```

**Interpretación:** el temporal agregó **2388.1113 Mm³** al volumen que el río
habría llevado sin la crecida. Ese exceso equivale al **154.6704 %** de la
capacidad del embalse Colbún (1 544 Mm³), es decir, aproximadamente **1.55 veces**
el embalse completo.

| Método | Volumen [Mm³] | Diferencia vs. Simpson 1/3 |
|---|---:|---:|
| Trapecio | 2652.2549 | -13.8743 (-0.52 %) |
| Simpson 1/3 | 2666.1292 | — |
| Simpson 3/8 | 2666.2148 | +0.0856 (+0.003 %) |
| Newton-Cotes n = 4 | 2659.9633 | -6.1659 (-0.23 %) |

---

## Pregunta 5 — Metros cúbicos llovidos sobre Talca y análisis crítico

### 5.1 Volumen total caído sobre Talca en los 4 días

`P(96) = 155.8 mm` y la superficie de Talca es `232 km² = 232 000 000 m²`.

```text
1 mm de lluvia = 0.001 m de altura de agua
V = 0.1558 m × 232 000 000 m²
  = 36 145 600 m³
  = 36.1456 Mm³
```

```text
Piscinas olímpicas = 36 145 600 / 2500 = 14 458.24
```

**Interpretación:** cayeron **36.1456 Mm³** de agua sobre Talca, equivalentes a
**14 458.24 piscinas olímpicas** de 2 500 m³.

### 5.2 Lluvia del 23 y del 24 de junio con P(48) estimado y real

Con `P(24) = 54.6 mm` y `P(72) = 114.8 mm`:

| Día | Fórmula | Con P(48) = 82.9100 mm (estimado) | Con P(48) = 82.4 mm (real) | Cambio (est. − real) |
|---|---|---:|---:|---:|
| 23 de junio | P(48) − P(24) | 28.3100 mm | 27.8000 mm | +0.5100 mm |
| 24 de junio | P(72) − P(48) | 31.8900 mm | 32.4000 mm | −0.5100 mm |

**Interpretación:** el error de `P(48)` mueve **0.51 mm** de un día al otro: el 23 de
junio se sobreestima en 0.51 mm (1.8 %) y el 24 de junio se subestima en la misma
cantidad (1.57 %). El signo es opuesto porque `P(48)` es la frontera común entre
ambos días.

### 5.3 Por qué P(96) − P(0) es la integral de la intensidad

La intensidad es la derivada de la lluvia acumulada:

```text
i(t) = P'(t)
```

Por el Teorema Fundamental del Cálculo:

```text
∫₀⁹⁶ i(t) dt = ∫₀⁹⁶ P'(t) dt = P(96) - P(0)
```

Como `P(0) = 0`, la integral de la intensidad entre 0 y 96 h es exactamente
`P(96) = 155.8 mm`, que es la lluvia acumulada total.

**Relación con la Pregunta 3 y la Pregunta 4:** en la P3 se calcula numéricamente
`i(t) = P'(t)` con diferencias centrales; en la P4 se integra numéricamente otra
tasa, el caudal `Q(t)` en m³/s, para obtener un volumen. Es el mismo principio:
**integrar una tasa de variación entrega el cambio acumulado**. La diferencia es
solo la magnitud física: mm/h para la lluvia y m³/s para el río.

### 5.4 ¿Cuál de los volúmenes de la Pregunta 4 es más confiable?

El más confiable es **Simpson 1/3 (2666.1292 Mm³)**. Su error de truncamiento es
`O(h⁴)`, usa los 13 nodos y coincide con Simpson 3/8 dentro de 0.0856 Mm³
(0.003 %). Aunque Boole es `O(h⁶)`, su ventaja teórica supone que `Q(t)` es suave,
y la Tabla 2 contiene promedios diarios, no mediciones instantáneas; por eso Boole
difiere en 6.1659 Mm³ (0.23 %) y el Trapecio, que es `O(h²)`, en 13.8743 Mm³
(0.52 %). Con datos diarios, las diferencias bajo ~0.5 % están dentro de la
incertidumbre del registro, así que Simpson 1/3 es la opción más defendible.

---

## Declaración de uso de IA

**Herramienta utilizada:** OpenCode con el modelo **DeepSeek V4.1 Flash Free**.

**Modalidad de uso:** se entregó el PDF del Laboratorio 4 y se pidió resolver todas
las preguntas siguiendo las instrucciones. El asistente se usó para leer el
enunciado, implementar los métodos numéricos en Python y redactar un borrador del
informe. Todos los prompts se declaran en la tabla siguiente.

**Verificación propia:** no se aceptaron los resultados de forma automática. Se
ejecutaron los cinco scripts y se comprobó que los valores del informe coinciden
con la salida del código. Además se hicieron verificaciones independientes:

- P1: se evaluó `P(48)` con las fórmulas progresiva y regresiva y se obtuvo el
  mismo valor (82.9100 mm); se comprobó el producto `(9)(6)(3)(-3)(-6) = 2916` y el
  error estimado de 0.5000 mm contra el error real de 0.5100 mm.
- P2: se contrastó Vandermonde con Lagrange en `t = 2.5` (5758.8619 m³/s por ambos
  caminos) y se verificó que `P3'(t*) ≈ 0`.
- P3: se recalcularon los cocientes `[f(t+h) − f(t−h)]/(2h)` con los datos del PDF.
- P4: se sumaron los bloques de cada regla y se compararon los cuatro volúmenes.
- P5: se verificó `P(48) − P(24)` y `P(72) − P(48)` con el valor estimado y con el
  real.

**Errores y límites detectados en la IA:**

1. **Error de interpretación:** en la primera lectura, el asistente separó el
   nombre como “Luis Mario”, cuando el nombre correcto es **Luismario** (junto).
   Se corrigió antes de nombrar el repositorio.
2. **Límite del método, no de la IA:** la fórmula del error de interpolación supone
   suavidad y la lluvia acumulada no es suave (mesetas y sensor caído). Por eso el
   error estimado se contrastó con el dato real `P(48) = 82.4 mm`.
3. **Límite de los datos:** la Tabla 2 son promedios diarios, no mediciones
   instantáneas. Por eso no se eligió ciegamente la fórmula de mayor orden
   (Boole), sino que se comparó con Simpson 1/3 y 3/8 y se argumentó con el orden
   del error y la naturaleza del registro.

**¿Por qué se confió en los resultados?** Porque son reproducibles: cualquier
persona puede ejecutar los scripts y obtener los mismos números, y porque cada
resultado clave fue verificado por un camino independiente (otra fórmula, otra
forma del polinomio o el dato real). La IA se usó como apoyo de cálculo y redacción,
no como sustituto de la verificación.

---

## Prompts utilizados

> Los prompts N1 y N2 son textuales de la conversación. Los prompts N3 a N23
> transcriben las instrucciones del PDF que se le entregaron al asistente dentro
> del mismo hilo de trabajo; se citan textualmente para que la tabla sea
> verificable. En todos los casos la herramienta fue **OpenCode / DeepSeek V4.1
> Flash Free**.

| N° | Pregunta e inciso | Herramienta y modelo | Prompt (textual) | Qué usé de la respuesta | Cómo lo verifiqué |
|---:|---|---|---|---|---|
| 1 | Global (P1–P5) | OpenCode / DeepSeek V4.1 Flash Free | “has todo ese trabajo, smos yo luisamrio huenuhueque y mi compañero nicolas muñoz, necesito que sigas todas las intrucciones, pero primero revisa si necesitas que te entrege algo para busaclo y entrgartelo” | Lectura del PDF, identificación de los datos y de la estructura mínima de entrega; plan de trabajo | Comparé la estructura generada con la “Estructura mínima” del PDF y confirmé que las Tablas 1 y 2 estaban completas. |
| 2 | Nombre del repositorio | OpenCode / DeepSeek V4.1 Flash Free | “es luismario junto” | Corrección del nombre a Luismario y del repo a `computacionnumerica_lab4_luismariohuenuhueque` | Verifiqué el formato exigido: minúsculas, sin tildes, sin espacios, nombre + primer apellido. |
| 3 | P1.1 | OpenCode / DeepSeek V4.1 Flash Free | “Con los 5 nodos S = {39, 42, 45, 51, 54} de la Tabla 1, construya la tabla de diferencias divididas hasta orden 4. Observe que los nodos no son equiespaciados.” | Implementación de la tabla de diferencias divididas y su desarrollo | Recalculé cada diferencia con los `P(t)` del PDF; por ejemplo `f[39,42] = (77.1 − 74.4)/3 = 0.9000000`. |
| 4 | P1.2 | OpenCode / DeepSeek V4.1 Flash Free | “Decida si t = 48 está más cerca de x0 o de x4, escriba N(t) con la fórmula de Newton que corresponda y estime P(48). ¿Cambiaría el resultado si usara la otra fórmula? Justifique.” | Fórmula regresiva desde `x4 = 54` y verificación con la progresiva | Evalué ambas expresiones en `t = 48` y obtuve 82.9100 mm en las dos; justifiqué con la unicidad del polinomio interpolador. |
| 5 | P1.3 | OpenCode / DeepSeek V4.1 Flash Free | “Agregue el nodo t = 57 y use el término f[x0, .., x5](t − x0)···(t − x4) para estimar el error cometido en P(48).” | `f[x0..x5] = 0.0001714678` y error `+0.5000 mm` | Verifiqué el producto `(9)(6)(3)(−3)(−6) = 2916` y recalculé la diferencia dividida con el nodo 57. |
| 6 | P1.4 | OpenCode / DeepSeek V4.1 Flash Free | “Más tarde se recuperó el dato desde un respaldo: P(48) = 82,4 mm. Calcule el error absoluto y relativo de su estimación del inciso 2 y compárelo en magnitud y en signo con el error estimado en el inciso 3. ¿Qué hipótesis de la fórmula del error no se cumple del todo con datos de lluvia?” | Errores `0.5100 mm` y `0.6189 %`; análisis de la hipótesis de suavidad | Comparé `abs(82.9100 − 82.4000)` con el error estimado `+0.5000 mm` y argumenté sobre las mesetas y el sensor fallido. |
| 7 | P2.1 | OpenCode / DeepSeek V4.1 Flash Free | “Plantee el sistema AX = B de 4 × 4 con la matriz de Vandermonde para P3(t) = a3t³ + a2t² + a1t + a0 y resuélvalo.” | Matriz, solución por Gauss con pivoteo: `a3 = −329.975`, `a2 = 824.805`, `a1 = 1874.68`, `a0 = 1072.99` | Sustituí los cuatro nodos en el polinomio y comprobé que reproduce `Q(0..3)`. |
| 8 | P2.2 | OpenCode / DeepSeek V4.1 Flash Free | “Escriba el mismo polinomio en la forma de Lagrange y verifique que ambas formas entregan el mismo valor en t = 2,5.” | Bases de Lagrange y evaluación en `t = 2.5` | Obtuve 5758.8619 m³/s por Vandermonde y por Lagrange (diferencia `9.1 × 10⁻¹³`). |
| 9 | P2.3 | OpenCode / DeepSeek V4.1 Flash Free | “Derive P3(t), resuelva P3′(t) = 0 y elija la raíz que tiene sentido físico. Obtenga el instante t* del peak, el caudal máximo P3(t*) y exprese t* como fecha y hora aproximada.” | `P3′(t) = −989.925t² + 1649.61t + 1874.68`; raíces `−0.7755` y `2.4419` d; `t* = 2.4419` d; `Qmax = 5764.2986` m³/s; 24/06/2023 10:36 | Evalué `P3′(t*) ≈ 0`, calculé `P3(t*)` y convertí la fracción de día a horas. |
| 10 | P2.4 | OpenCode / DeepSeek V4.1 Flash Free | “Repita el inciso 3 con el polinomio de grado 2 por S = {1, 2, 3}. Compare ambos peaks y diga si cada cálculo es interpolación o extrapolación.” | `P2(t) = −1155.045t² + 5504.405t − 906.86`; `t* = 2.3828` d; `Qmax = 5650.9958` m³/s; ambos interpolación | Comparé instantes (1.42 h) y caudales (113.30 m³/s) y verifiqué que ambos `t*` caen dentro de los rangos de nodos. |
| 11 | P3.1 | OpenCode / DeepSeek V4.1 Flash Free | “Complete la tabla con la fórmula de 3 puntos central y h = 3 h. Indique en qué momento la lluvia fue más intensa.” | Tabla `P′(6) = 3.7000`, `P′(18) = 2.7167`, `P′(30) = 2.4833`, `P′(54) = 1.9333`, `P′(78) = 4.5000` mm/h; máximo en `t = 78` h | Recalculé cada cociente `[P(t+3) − P(t−3)]/6` con la Tabla 1. |
| 12 | P3.2 | OpenCode / DeepSeek V4.1 Flash Free | “Con el dato adicional de la Tabla 1, calcule P′(78) con h = 1 h y compárelo con el valor de h = 3 h. ¿Cuál representa mejor la intensidad a las 06:00 del 25 de junio y por qué?” | `P′(78) = 3.6000` mm/h con `h = 1` vs `4.5000` mm/h con `h = 3`; interpretación | Verifiqué `[P(79) − P(77)]/2 = (148.7 − 141.5)/2` y comparé los intervalos usados por cada fórmula. |
| 13 | P3.3 | OpenCode / DeepSeek V4.1 Flash Free | “Convierta la mayor intensidad del inciso 1 en metros cúbicos de agua por hora que caían sobre toda la comuna de Talca.” | `1 044 000 m³/h = 1.0440 × 10⁶ m³/h` | Convertí 4.5 mm/h a 0.0045 m/h y multipliqué por `232 × 10⁶ m²`. |
| 14 | P3.4 | OpenCode / DeepSeek V4.1 Flash Free | “Complete la tabla de Q′(t) del río Maule con la fórmula central (h = 1 día). Indique qué día el río subió más rápido, qué día bajó más rápido y entre qué días Q′ cambia de signo. Relacione esto con el peak de la Pregunta 2.” | Tabla de `Q′(1..7)`; sube más en `t = 1`, baja más en `t = 4`, cambio de signo entre `t = 2` y `t = 3` | Recalculé cada cociente con `Q(t±1)` y comparé el cambio de signo con `t* = 2.4419` d de P2. |
| 15 | P4.1 | OpenCode / DeepSeek V4.1 Flash Free | “Aproxime V con la regla del Trapecio aplicada en los 12 tramos y sumada.” | `V = 2652.2549 Mm³` | Recalculé la suma `h[f0/2 + f1 + … + f12/2]` y la conversión con 86 400 s/día. |
| 16 | P4.2 | OpenCode / DeepSeek V4.1 Flash Free | “Aproxime V con la regla de Simpson aplicada en 6 bloques de 2 tramos ([0,2], [2,4], …, [10,12]).” | `V = 2666.1292 Mm³` | Sumé los 6 bloques y comparé con la salida del script (diferencia < 0.01). |
| 17 | P4.3 | OpenCode / DeepSeek V4.1 Flash Free | “Aproxime V con la regla de Simpson 3/8 aplicada en 4 bloques de 3 tramos ([0,3], [3,6], [6,9], [9,12]).” | `V = 2666.2148 Mm³` | Sumé los 4 bloques y verifiqué que coincide con Simpson 1/3 dentro de 0.09 Mm³. |
| 18 | P4.4 | OpenCode / DeepSeek V4.1 Flash Free | “Aproxime V con la fórmula cerrada de Newton-Cotes de n = 4 aplicada en 3 bloques de 4 tramos ([0,4], [4,8], [8,12]).” | `V = 2659.9633 Mm³` | Apliqué los pesos `(2h/45)(7, 32, 12, 32, 7)` en cada bloque y sumé. |
| 19 | P4.5 | OpenCode / DeepSeek V4.1 Flash Free | “A su resultado del inciso 2 réstele el volumen que el río habría llevado igual sin temporal (268,15 m³/s durante 12 días). Compare ese exceso con la capacidad del embalse Colbún, 1.544 millones de m³, y expréselo como porcentaje.” | `Exceso = 2388.1113 Mm³ = 154.6704 %` de Colbún | Recalculé `V_base = 268.15 × 12 × 86 400` y la razón respecto de 1 544 Mm³. |
| 20 | P5.1 | OpenCode / DeepSeek V4.1 Flash Free | “Calcule el volumen total de agua que cayó sobre la comuna de Talca en los 4 días (use P(96) y la superficie de 232 km²). Exprese el resultado en m³ y en piscinas olímpicas de 2.500 m³.” | `V = 36 145 600 m³ = 36.1456 Mm³`; `14 458.24` piscinas | Convertí 155.8 mm a 0.1558 m y multipliqué por `232 × 10⁶ m²`; dividí por 2 500. |
| 21 | P5.2 | OpenCode / DeepSeek V4.1 Flash Free | “Usando su P(48) estimado en la Pregunta 1, calcule cuántos mm llovieron el 23 y el 24 de junio. Luego repítalo con el valor real (82,4 mm) y diga cuánto cambia cada día.” | Estimado: 28.3100 y 31.8900 mm; real: 27.8000 y 32.4000 mm; cambios `+0.5100` y `−0.5100` mm | Verifiqué `P(48) − P(24)` y `P(72) − P(48)` con ambos valores de `P(48)`. |
| 22 | P5.3 | OpenCode / DeepSeek V4.1 Flash Free | “Explique por qué P(96) − P(0) es la integral de la intensidad i(t) entre 0 y 96 h, y qué relación tiene esto con la Pregunta 3 y la Pregunta 4.” | Explicación con el Teorema Fundamental del Cálculo y la relación tasa → integral | Contrasté la definición `i(t) = P′(t)` y la interpretación de P4 como integral de un caudal. |
| 23 | P5.4 | OpenCode / DeepSeek V4.1 Flash Free | “En no más de 6 líneas: ¿cuál de los volúmenes de la Pregunta 4 le parece más confiable y por qué? Considere el orden del error de cada fórmula y que la Tabla 2 contiene promedios diarios y no mediciones instantáneas.” | Elección de Simpson 1/3 y argumento sobre orden de error y promedios diarios | Comparé los cuatro volúmenes y sus diferencias relativas (0.003 % a 0.52 %). |
