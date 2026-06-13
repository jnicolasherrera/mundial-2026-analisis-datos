"""
analisis.py
===========
Analisis de datos de futbol internacional + foco en el Mundial 2026.

Produce:
  a) Limpieza: separa partidos jugados de fixtures futuros del Mundial 2026.
  b) Analisis historico: top selecciones por win-rate, evolucion de goles
     por decada, ventaja de jugar de local.
  c) Foco Mundial: rendimiento historico SOLO en "FIFA World Cup".
  d) Prediccion educativa: rating Elo recorriendo todos los partidos
     cronologicamente y ranking de las selecciones del Mundial 2026.

Genera graficos PNG en graficos/ y resumen por consola.

Fuente de datos: Mart Jurisoo - https://github.com/martj42/international_results

Uso:
    python analisis.py
"""

import os
import matplotlib

matplotlib.use("Agg")  # backend sin pantalla (servidor)
import matplotlib.pyplot as plt
import pandas as pd

# ---------------------------------------------------------------------------
# Configuracion
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
GRAFICOS_DIR = os.path.join(BASE_DIR, "graficos")
os.makedirs(GRAFICOS_DIR, exist_ok=True)

# Estilo limpio y legible
plt.rcParams.update({
    "figure.dpi": 150,
    "savefig.dpi": 150,
    "font.size": 11,
    "axes.titlesize": 14,
    "axes.titleweight": "bold",
    "axes.grid": True,
    "grid.alpha": 0.3,
    "axes.spines.top": False,
    "axes.spines.right": False,
})

AZUL = "#1f6feb"
VERDE = "#2ca02c"
NARANJA = "#ff7f0e"


def banner(txt: str) -> None:
    print("\n" + "=" * 70)
    print(txt)
    print("=" * 70)


# ---------------------------------------------------------------------------
# a) Carga y limpieza
# ---------------------------------------------------------------------------
def cargar_y_limpiar():
    df = pd.read_csv(os.path.join(DATA_DIR, "results.csv"))
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df["year"] = df["date"].dt.year
    df["decade"] = (df["year"] // 10) * 10

    # Partidos jugados = score no-NA en ambos lados
    jugados = df[df["home_score"].notna() & df["away_score"].notna()].copy()
    jugados["home_score"] = jugados["home_score"].astype(int)
    jugados["away_score"] = jugados["away_score"].astype(int)

    # Fixtures futuros (sin score). El dataset solo trae los del Mundial 2026.
    futuros = df[df["home_score"].isna() | df["away_score"].isna()].copy()
    fixtures_m2026 = futuros[futuros["tournament"] == "FIFA World Cup"].copy()

    banner("a) LIMPIEZA")
    print(f"Filas totales en results.csv : {len(df):,}")
    print(f"Partidos JUGADOS (score)     : {len(jugados):,}")
    print(f"Fixtures FUTUROS (sin score) : {len(futuros):,}")
    print(f"  de los cuales Mundial 2026 : {len(fixtures_m2026):,}")
    print(f"Rango temporal jugados       : {jugados['year'].min()} -> {jugados['year'].max()}")
    return jugados, fixtures_m2026


# ---------------------------------------------------------------------------
# Helper: tabla larga equipo-por-fila con resultado
# ---------------------------------------------------------------------------
def construir_tabla_equipos(jugados: pd.DataFrame) -> pd.DataFrame:
    """Convierte cada partido en 2 filas (una por equipo) con W/D/L y goles."""
    casa = pd.DataFrame({
        "team": jugados["home_team"],
        "gf": jugados["home_score"],
        "ga": jugados["away_score"],
        "tournament": jugados["tournament"],
    })
    visita = pd.DataFrame({
        "team": jugados["away_team"],
        "gf": jugados["away_score"],
        "ga": jugados["home_score"],
        "tournament": jugados["tournament"],
    })
    largo = pd.concat([casa, visita], ignore_index=True)
    largo["win"] = (largo["gf"] > largo["ga"]).astype(int)
    largo["draw"] = (largo["gf"] == largo["ga"]).astype(int)
    largo["loss"] = (largo["gf"] < largo["ga"]).astype(int)
    return largo


def win_rate_table(largo: pd.DataFrame, min_partidos: int = 100) -> pd.DataFrame:
    agg = largo.groupby("team").agg(
        partidos=("win", "size"),
        victorias=("win", "sum"),
        empates=("draw", "sum"),
        derrotas=("loss", "sum"),
    )
    agg = agg[agg["partidos"] >= min_partidos].copy()
    agg["win_rate"] = agg["victorias"] / agg["partidos"] * 100
    return agg.sort_values("win_rate", ascending=False)


# ---------------------------------------------------------------------------
# b) Analisis historico
# ---------------------------------------------------------------------------
def analisis_historico(jugados: pd.DataFrame):
    banner("b) ANALISIS HISTORICO")

    # --- Top 15 por win-rate (min 100 partidos) ---
    largo = construir_tabla_equipos(jugados)
    wr = win_rate_table(largo, min_partidos=100)
    top15 = wr.head(15)

    print("\nTop 15 selecciones por win-rate (min. 100 partidos):")
    for i, (team, row) in enumerate(top15.iterrows(), 1):
        print(f"  {i:2d}. {team:<18} {row['win_rate']:5.1f}%  "
              f"({int(row['victorias'])}V-{int(row['empates'])}E-"
              f"{int(row['derrotas'])}D en {int(row['partidos'])} PJ)")

    # --- Evolucion de goles por partido por decada ---
    jugados = jugados.copy()
    jugados["total_goles"] = jugados["home_score"] + jugados["away_score"]
    por_decada = jugados.groupby("decade").agg(
        goles_promedio=("total_goles", "mean"),
        partidos=("total_goles", "size"),
    )
    # Filtramos decadas con muestra razonable
    por_decada = por_decada[por_decada["partidos"] >= 30]

    print("\nGoles promedio por partido por decada:")
    for dec, row in por_decada.iterrows():
        print(f"  {int(dec)}s : {row['goles_promedio']:.2f} goles/partido "
              f"({int(row['partidos'])} partidos)")

    # --- Ventaja de jugar de local ---
    # Solo partidos NO neutrales para medir ventaja de localia real.
    no_neutral = jugados[jugados["neutral"] == False]
    n = len(no_neutral)
    local_win = (no_neutral["home_score"] > no_neutral["away_score"]).mean() * 100
    empate = (no_neutral["home_score"] == no_neutral["away_score"]).mean() * 100
    visita_win = (no_neutral["home_score"] < no_neutral["away_score"]).mean() * 100

    # Comparacion en campo neutral
    neutral = jugados[jugados["neutral"] == True]
    nn = len(neutral)
    n_local_win = (neutral["home_score"] > neutral["away_score"]).mean() * 100
    n_empate = (neutral["home_score"] == neutral["away_score"]).mean() * 100
    n_visita_win = (neutral["home_score"] < neutral["away_score"]).mean() * 100

    print("\nVentaja de localia (partidos NO neutrales, n=%d):" % n)
    print(f"  Gana LOCAL    : {local_win:.1f}%")
    print(f"  EMPATE        : {empate:.1f}%")
    print(f"  Gana VISITANTE: {visita_win:.1f}%")
    print(f"\nCampo NEUTRAL (n=%d) — control:" % nn)
    print(f"  Gana 'local'  : {n_local_win:.1f}%")
    print(f"  EMPATE        : {n_empate:.1f}%")
    print(f"  Gana 'visita' : {n_visita_win:.1f}%")

    ventaja = {
        "local": local_win, "empate": empate, "visita": visita_win, "n": n,
        "n_local": n_local_win, "n_empate": n_empate, "n_visita": n_visita_win, "nn": nn,
    }
    return top15, por_decada, ventaja


# ---------------------------------------------------------------------------
# c) Foco Mundial (solo "FIFA World Cup")
# ---------------------------------------------------------------------------
def foco_mundial(jugados: pd.DataFrame):
    banner('c) FOCO MUNDIAL — partidos cuyo tournament contiene "FIFA World Cup"')

    mundial = jugados[jugados["tournament"].str.contains("FIFA World Cup", na=False)]
    # Excluimos qualification para quedarnos con fases finales puras
    finales = mundial[mundial["tournament"] == "FIFA World Cup"]

    print(f"Partidos con 'FIFA World Cup' (incl. clasificacion): {len(mundial):,}")
    print(f"Partidos de fase final del Mundial                 : {len(finales):,}")

    largo = construir_tabla_equipos(finales)
    wc = win_rate_table(largo, min_partidos=20)
    top = wc.head(15)

    print("\nMejores selecciones en fases finales del Mundial (min. 20 PJ, por win-rate):")
    for i, (team, row) in enumerate(top.iterrows(), 1):
        print(f"  {i:2d}. {team:<16} {row['win_rate']:5.1f}%  "
              f"({int(row['victorias'])}V-{int(row['empates'])}E-"
              f"{int(row['derrotas'])}D en {int(row['partidos'])} PJ)")

    return top


# ---------------------------------------------------------------------------
# d) Prediccion educativa: rating Elo
# ---------------------------------------------------------------------------
def calcular_elo(jugados: pd.DataFrame, fixtures_m2026: pd.DataFrame):
    banner("d) MODELO ELO (educativo) + FAVORITOS MUNDIAL 2026")
    print("** AVISO: este es un modelo Elo SIMPLE con fines EDUCATIVOS.")
    print("** NO es una prediccion seria. No considera plantel, lesiones,")
    print("** forma reciente, valor de mercado ni contexto del torneo.\n")

    # Parametros estandar de Elo para futbol
    K_BASE = 30           # factor de aprendizaje
    VENTAJA_LOCAL = 65    # bonus de Elo por jugar de local (no neutral)
    ELO_INICIAL = 1500

    elo = {}

    def get(t):
        return elo.get(t, ELO_INICIAL)

    # Recorremos cronologicamente
    orden = jugados.sort_values("date")
    for row in orden.itertuples(index=False):
        h, a = row.home_team, row.away_team
        hs, as_ = row.home_score, row.away_score
        eh, ea = get(h), get(a)

        # Ventaja de localia salvo campo neutral
        bonus = 0 if row.neutral else VENTAJA_LOCAL
        # Esperado (logistica Elo)
        exp_h = 1 / (1 + 10 ** (-((eh + bonus) - ea) / 400))
        exp_a = 1 - exp_h

        if hs > as_:
            res_h, res_a = 1.0, 0.0
        elif hs < as_:
            res_h, res_a = 0.0, 1.0
        else:
            res_h, res_a = 0.5, 0.5

        # Multiplicador por margen de goles (suaviza goleadas)
        margen = abs(hs - as_)
        mult = 1.0 if margen <= 1 else (1.5 if margen == 2 else (1.75 + (margen - 3) / 8))

        elo[h] = eh + K_BASE * mult * (res_h - exp_h)
        elo[a] = ea + K_BASE * mult * (res_a - exp_a)

    # Selecciones que juegan el Mundial 2026 (aparecen en fixtures futuros)
    equipos_2026 = sorted(set(fixtures_m2026["home_team"]) | set(fixtures_m2026["away_team"]))
    # Filtramos placeholders tipo "Group X Winner" que no tengan Elo real
    ranking = []
    for t in equipos_2026:
        if t in elo:  # solo selecciones con historial
            ranking.append((t, elo[t]))
    ranking.sort(key=lambda x: x[1], reverse=True)

    print(f"Selecciones distintas en fixtures Mundial 2026 : {len(equipos_2026)}")
    print(f"  con historial/Elo calculable                : {len(ranking)}\n")

    print("TOP 10 FAVORITOS Mundial 2026 segun Elo final (modelo educativo):")
    top10 = ranking[:10]
    for i, (t, r) in enumerate(top10, 1):
        print(f"  {i:2d}. {t:<16} Elo {r:6.0f}")

    return top10, ranking


# ---------------------------------------------------------------------------
# Graficos
# ---------------------------------------------------------------------------
def grafico_winrate(top15: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(10, 7))
    datos = top15.iloc[::-1]  # invertir para barra horizontal de mayor arriba
    ax.barh(datos.index, datos["win_rate"], color=AZUL)
    for y, (team, row) in enumerate(datos.iterrows()):
        ax.text(row["win_rate"] + 0.4, y, f"{row['win_rate']:.1f}%",
                va="center", fontsize=9)
    ax.set_xlabel("Win-rate (%)")
    ax.set_title("Top 15 selecciones por win-rate\n(mínimo 100 partidos, 1872–2026)")
    ax.set_xlim(0, max(datos["win_rate"]) + 6)
    fig.tight_layout()
    ruta = os.path.join(GRAFICOS_DIR, "01_top_winrate.png")
    fig.savefig(ruta)
    plt.close(fig)
    return ruta


def grafico_goles_decada(por_decada: pd.DataFrame):
    fig, ax = plt.subplots(figsize=(10, 6))
    x = [f"{int(d)}s" for d in por_decada.index]
    ax.plot(x, por_decada["goles_promedio"], marker="o", color=NARANJA, linewidth=2.2)
    for xi, yi in zip(x, por_decada["goles_promedio"]):
        ax.text(xi, yi + 0.05, f"{yi:.2f}", ha="center", fontsize=8)
    ax.set_ylabel("Goles promedio por partido")
    ax.set_xlabel("Década")
    ax.set_title("Evolución de goles por partido por década\n(fútbol internacional)")
    plt.xticks(rotation=45)
    fig.tight_layout()
    ruta = os.path.join(GRAFICOS_DIR, "02_goles_por_decada.png")
    fig.savefig(ruta)
    plt.close(fig)
    return ruta


def grafico_elo_2026(top10):
    fig, ax = plt.subplots(figsize=(10, 7))
    equipos = [t for t, _ in top10][::-1]
    valores = [r for _, r in top10][::-1]
    ax.barh(equipos, valores, color=VERDE)
    for y, v in enumerate(valores):
        ax.text(v + 3, y, f"{v:.0f}", va="center", fontsize=9)
    ax.set_xlabel("Rating Elo (modelo educativo)")
    ax.set_title("Top 10 favoritos Mundial 2026 según Elo\n(modelo SIMPLE / educativo — no es predicción seria)")
    ax.set_xlim(min(valores) - 40, max(valores) + 40)
    fig.tight_layout()
    ruta = os.path.join(GRAFICOS_DIR, "03_favoritos_elo_2026.png")
    fig.savefig(ruta)
    plt.close(fig)
    return ruta


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    jugados, fixtures_m2026 = cargar_y_limpiar()
    top15, por_decada, ventaja = analisis_historico(jugados)
    top_mundial = foco_mundial(jugados)
    top10_elo, ranking_elo = calcular_elo(jugados, fixtures_m2026)

    banner("GENERANDO GRAFICOS PNG")
    r1 = grafico_winrate(top15)
    r2 = grafico_goles_decada(por_decada)
    r3 = grafico_elo_2026(top10_elo)
    for r in (r1, r2, r3):
        print(f"  guardado: {r}")

    banner("LISTO")
    print("Analisis completado sin errores.")


if __name__ == "__main__":
    main()
