# Laboratorio 4 — Sistema frontal de junio de 2023 en el Maule

- **Asignatura:** Computación Numérica
- **Integrantes:** Luismario Huenuhueque y Nicolás Muñoz
- **Sección:** 2
- **Repositorio:** `computacionnumerica_lab4_luismariohuenuhueque_NicolasMunoz`
## Descripción

Este repositorio resuelve las cinco preguntas del Laboratorio 4 usando dos registros
reales del sistema frontal que afectó a la zona centro-sur de Chile entre el 22 y el
26 de junio de 2023:

- **Tabla 1:** lluvia acumulada en Talca, registrada cada 3 horas (mm), con el dato
  perdido en `t = 48` h (24 de junio a las 00:00) y dos lecturas horarias adicionales.
- **Tabla 2:** caudal medio diario del río Maule cerca de Constitución (m³/s), entre el
  15 de junio y el 15 de julio de 2023 (31 días, `t = 0` el 22 de junio).

Se aplican interpolación de Newton, Vandermonde y Lagrange, diferenciación numérica de
3 puntos, integración de Newton-Cotes por tramos y conversión de unidades. Todos los
métodos están implementados desde cero con la biblioteca estándar de Python.

## Estructura del repositorio

```text
computacionnumerica_lab4_luismariohuenuhueque/
├── README.md
├── informe.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── lluvia_talca.csv
│   └── caudal_maule.csv
├── src/
│   ├── utils.py
│   ├── p1_newton.py
│   ├── p2_vandermonde_lagrange.py
│   ├── p3_derivacion.py
│   ├── p4_integracion.py
│   ├── p5_volumenes.py
│   └── plots.py
└── results/
    ├── p1_diferencias_divididas.csv
    ├── p1_resumen.md
    ├── p2_vandermonde.csv
    ├── p2_resumen.md
    ├── p3_tabla_P.csv
    ├── p3_tabla_Q.csv
    ├── p3_resumen.md
    ├── p4_volumenes.csv
    ├── p4_resumen.md
    ├── p5_resumen.md
    └── figures/
        ├── p1_lluvia_talca.svg
        ├── p2_caudal_maule.svg
        ├── p3_intensidad_lluvia.svg
        └── p4_caudal_integracion.svg
```

## Cómo ejecutar

**Requisitos:** Python 3.10 o superior (probado con Python 3.14). No se requieren
dependencias externas: todo usa la biblioteca estándar (`csv`, `math`, `datetime`,
`pathlib`). Por eso `requirements.txt` solo contiene la versión sugerida.

Desde la raíz del repositorio:

```bash
python src/p1_newton.py
python src/p2_vandermonde_lagrange.py
python src/p3_derivacion.py
python src/p4_integracion.py
python src/p5_volumenes.py
python src/plots.py
```

Cada script imprime el desarrollo en consola y escribe sus resultados en `results/`.
Los gráficos se guardan como SVG en `results/figures/`.

## Herramientas de IA utilizadas

- **OpenCode (modelo DeepSeek V4.1 Flash Free):** apoyo en la lectura del enunciado,
  implementación de los métodos y redacción del borrador del informe. El detalle de
  cada prompt, su uso y su verificación está en la sección **Prompts utilizados** de
  `informe.md`.
