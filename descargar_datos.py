"""
descargar_datos.py
==================
Descarga los datasets de resultados de futbol internacional desde el
repositorio de Mart Jurisoo (martj42/international_results) a la carpeta data/.

Fuente: https://github.com/martj42/international_results
Licencia: CC BY 4.0 — credito a Mart Jurisoo.

Uso:
    python descargar_datos.py
"""

import os
import sys
import urllib.request
import urllib.error

# Carpeta de destino (relativa a este script)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")

# URLs verificadas (GitHub raw, sin API key)
BASE_URL = "https://raw.githubusercontent.com/martj42/international_results/master"
ARCHIVOS = {
    "results.csv": f"{BASE_URL}/results.csv",       # ~49k partidos 1872->2026
    "goalscorers.csv": f"{BASE_URL}/goalscorers.csv",
    "shootouts.csv": f"{BASE_URL}/shootouts.csv",
}


def descargar(nombre: str, url: str, destino: str) -> bool:
    """Descarga un archivo individual con manejo de errores."""
    ruta = os.path.join(destino, nombre)
    try:
        print(f"  -> Descargando {nombre} ...", flush=True)
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            datos = resp.read()
        with open(ruta, "wb") as f:
            f.write(datos)
        kb = len(datos) / 1024
        print(f"     OK  ({kb:,.1f} KB) -> {ruta}")
        return True
    except urllib.error.HTTPError as e:
        print(f"     ERROR HTTP {e.code} al descargar {nombre}: {e.reason}", file=sys.stderr)
    except urllib.error.URLError as e:
        print(f"     ERROR de red al descargar {nombre}: {e.reason}", file=sys.stderr)
    except Exception as e:  # noqa: BLE001
        print(f"     ERROR inesperado al descargar {nombre}: {e}", file=sys.stderr)
    return False


def main() -> int:
    os.makedirs(DATA_DIR, exist_ok=True)
    print(f"Carpeta de datos: {DATA_DIR}\n")

    exitos = 0
    for nombre, url in ARCHIVOS.items():
        if descargar(nombre, url, DATA_DIR):
            exitos += 1

    print(f"\nDescargas completadas: {exitos}/{len(ARCHIVOS)}")
    if exitos != len(ARCHIVOS):
        print("Atencion: faltan archivos. Revisa tu conexion y volve a intentar.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
