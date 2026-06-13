# ⚽ Fútbol Internacional y el Mundial 2026 — Análisis de Datos

Proyecto de análisis exploratorio de **154 años de fútbol internacional** (1872–2026) con
foco en el **Mundial 2026**, construido íntegramente en Python con `pandas` y `matplotlib`.

El proyecto descarga datos reales, los limpia, responde preguntas históricas concretas y
cierra con un **modelo Elo educativo** que rankea a las 48 selecciones clasificadas al
Mundial 2026.

> Autor: **Nicolás Herrera** — Data Analyst.

---

## ¿Qué hace?

1. **Descarga** tres datasets reales desde el repositorio público de Mart Jürisoo
   (resultados, goleadores y definiciones por penales).
2. **Limpia y separa** los **49.409 partidos jugados** de los **68 fixtures futuros**
   del Mundial 2026 (que vienen en el dataset con el marcador en `NA`).
3. **Análisis histórico:**
   - Top 15 selecciones por *win-rate* (mínimo 100 partidos).
   - Evolución del promedio de goles por partido, década a década.
   - Cuantificación de la **ventaja de jugar de local**.
4. **Foco Mundial:** rendimiento histórico de las selecciones **solo en fases finales de la
   Copa del Mundo FIFA**.
5. **Predicción educativa:** un rating **Elo** recorre cronológicamente todos los partidos
   de la historia y, con el Elo final, ordena a los favoritos del Mundial 2026.
6. Genera **3 gráficos PNG** de alta resolución (`dpi=150`) en `graficos/`.

Además, el proyecto incluye un **notebook profesional** (`notebook_mundial_2026.ipynb`) que
recorre todo el análisis como **caso de estudio narrado**, con visualizaciones variadas en
`matplotlib`, `seaborn` y `plotly` (incluyendo **gráficos interactivos**).

---

## 📓 Notebook interactivo (caso de estudio)

`notebook_mundial_2026.ipynb` es la versión "portafolio" del análisis: celdas markdown +
código bien narradas en español, que cubren intro, carga/limpieza, EDA con múltiples
librerías, ventaja de localía, foco Mundial, el modelo Elo y conclusiones.

- **Notebook ejecutado (con outputs y gráficos embebidos):** `notebook_mundial_2026.ipynb`
- **Versión HTML para leer sin Jupyter:** `notebook_mundial_2026.html`
- **Gráficos interactivos (plotly, HTML autónomo) en `graficos/`:**
  - `04_goles_por_decada_interactivo.html`
  - `05_favoritos_elo_2026_interactivo.html`

Para regenerarlo:

```bash
source .venv/bin/activate
jupyter nbconvert --to notebook --execute --inplace notebook_mundial_2026.ipynb
jupyter nbconvert --to html notebook_mundial_2026.ipynb
```

---

## Fuente de datos

**International football results from 1872 to 2026** — recopilado y mantenido por
**Mart Jürisoo**.

- Repositorio: https://github.com/martj42/international_results
- Archivos usados: `results.csv`, `goalscorers.csv`, `shootouts.csv`
- Licencia: CC BY 4.0. Todo el crédito de los datos es de Mart Jürisoo.

---

## Cómo correrlo

```bash
# 1. Crear entorno e instalar dependencias
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 2. Descargar los datos
python descargar_datos.py

# 3. Ejecutar el análisis (imprime hallazgos y genera los PNG)
python analisis.py
```

Los gráficos quedan en `graficos/`:

- `01_top_winrate.png` — Top 15 selecciones por win-rate.
- `02_goles_por_decada.png` — Evolución de goles por partido por década.
- `03_favoritos_elo_2026.png` — Top 10 favoritos del Mundial 2026 según Elo.

---

## Principales hallazgos (números reales del análisis)

### 🏆 Top selecciones por win-rate histórico (mín. 100 partidos)

Encabezan curiosidades de microestados (Jersey, Guernsey, Tahití) que juegan casi siempre
contra rivales muy débiles. Entre las **potencias reales**:

- **Brasil** lidera con **63,5%** de victorias (672V-216E-171D en 1.059 partidos).
- **España** **58,9%** · **Alemania** **58,1%** · **Inglaterra** **57,3%**.
- **Argentina** **55,4%** (592V-257E-220D en 1.069 partidos).
- Completan el top: Corea del Sur (53,5%), Italia (53,4%), Croacia (52,8%), Países Bajos (51,5%).

### ⚽ El fútbol mete cada vez menos goles

El promedio de goles por partido **se desplomó** con el correr de las décadas:

- **1880s: 5,58** goles por partido (cuando el deporte recién nacía).
- **1950s: 4,00** · **1970s: 2,97** · **1980s: 2,53** (mínimo histórico).
- **2020s: 2,71** goles por partido — el juego moderno se estabilizó cerca de 2,7.

### 🏟️ La ventaja de jugar de local es real y medible

Sobre **36.350 partidos NO neutrales**:

- Gana el **LOCAL: 50,7%** · Empate: 22,9% · Gana el visitante: **26,4%**.

Como control, en **13.059 partidos en cancha neutral** la diferencia se achica fuerte
(44,2% vs 33,4%), lo que confirma que **~6-7 puntos porcentuales** de la ventaja del local
se explican por jugar en casa.

### 🌍 Quién rinde de verdad en el Mundial (fases finales, 968 partidos)

Por win-rate en Copas del Mundo (mín. 20 partidos):

1. **Brasil — 66,7%** (76V-19E-19D)
2. **Alemania — 60,7%** (68V-21E-23D)
3. Países Bajos — 54,5%
4. Italia — 54,2%
5. **Francia — 53,4%** · **Argentina — 53,4%**

### 🔮 Favoritos del Mundial 2026 según Elo (modelo educativo)

Top 10 entre las 48 selecciones de los fixtures, según el Elo final tras procesar toda la
historia cronológicamente:

| # | Selección | Elo |
|---|-----------|-----|
| 1 | Argentina | 2166 |
| 2 | España | 2160 |
| 3 | Francia | 2091 |
| 4 | Brasil | 2070 |
| 5 | Colombia | 2046 |
| 6 | Portugal | 2040 |
| 7 | Inglaterra | 2039 |
| 8 | Alemania | 2011 |
| 9 | Países Bajos | 1998 |
| 10 | Japón | 1990 |

---

## ⚠️ Disclaimer del modelo Elo

El ranking de favoritos sale de un **modelo Elo simple, con fines educativos y de portafolio**.

- Parte de un Elo inicial de **1500** para todas las selecciones, factor `K=30`, bonus de
  **+65** de localía (anulado en cancha neutral) y un multiplicador por margen de goles.
- **NO** es una predicción seria ni un consejo de apuestas. **No** modela el plantel actual,
  lesiones, forma reciente, valor de mercado, cuerpo técnico ni el contexto del torneo.
- Un Elo se construye con resultados pasados, por lo que premia la **consistencia histórica
  reciente** y puede sobre/sub-valorar a selecciones según su calendario.

En resumen: una herramienta linda para *ver* la fuerza relativa acumulada, no un oráculo.

---

## Estructura del proyecto

```
mundial-2026/
├── descargar_datos.py            # descarga los 3 CSV a data/
├── analisis.py                   # análisis completo + generación de gráficos
├── notebook_mundial_2026.ipynb   # caso de estudio narrado (ejecutado, con outputs)
├── notebook_mundial_2026.html    # export HTML del notebook
├── requirements.txt
├── README.md
├── data/                         # CSV descargados (results, goalscorers, shootouts)
└── graficos/                     # PNG (dpi=150) + HTML interactivos de plotly
```
