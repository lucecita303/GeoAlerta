"""Genera un HTML Folium a partir de datos de inferencia trazables."""

import argparse
import csv
from dataclasses import dataclass
from html import escape
import json
from math import isfinite
from pathlib import Path

import folium
from branca.colormap import LinearColormap
from branca.element import Element


HEADER = ("latitude", "longitude", "block_id", "susceptibility_score")
SALIDA_PREDETERMINADA = Path("results/maps/geoalerta.html")
PAMPLONA = (7 + 23 / 60, -72 - 39 / 60)
PLAN = (
    "https://www.pamplona-nortedesantander.gov.co/Transparencia/Normatividad/"
    "ACUERDO%20Nro.%20010%20DE%202024.pdf#page=51"
)
SEGUIMIENTO = (
    "https://pamplona-nortedesantander.gov.co/Transparencia/InformesdeGestion/"
    "1.%20INFORME%20T%C3%89CNICO%20FINANCIERO%20AVANCE%20PDM%20-%20I%20SEM.2026%20PAMPLONA.pdf#page=83"
)


@dataclass(frozen=True)
class Celda:
    lat: float
    lon: float
    bloque: str
    puntaje: float


def numero(valor, minimo, maximo, contexto):
    """Rechaza datos ausentes, infinitos y fuera del esquema."""
    if isinstance(valor, bool):
        raise ValueError(f"{contexto}: se esperaba un número.")
    try:
        n = float(valor)
    except (TypeError, ValueError):
        raise ValueError(f"{contexto}: se esperaba un número.") from None
    if not isfinite(n) or not minimo <= n <= maximo:
        raise ValueError(f"{contexto}: valor fuera de [{minimo}, {maximo}].")
    return n


def leer_predicciones(ruta):
    celdas, coordenadas = [], set()
    with ruta.open(encoding="utf-8-sig", newline="") as archivo:
        lector = csv.DictReader(archivo, strict=True)
        if tuple(lector.fieldnames or ()) != HEADER:
            raise ValueError("Encabezado requerido: " + ",".join(HEADER))
        for fila in lector:
            linea = f"{ruta.name}, línea {lector.line_num}"
            if None in fila or any(fila[k] is None for k in HEADER):
                raise ValueError(f"{linea}: número de columnas incorrecto.")
            lat = numero(fila["latitude"], -90, 90, f"{linea}, latitude")
            lon = numero(fila["longitude"], -180, 180, f"{linea}, longitude")
            bloque = fila["block_id"].strip()
            if not bloque or len(bloque) > 100 or not bloque.isprintable():
                raise ValueError(f"{linea}: block_id vacío, muy largo o no imprimible.")
            puntaje = numero(fila["susceptibility_score"], 0, 1, f"{linea}, score")
            if (lat, lon) in coordenadas:
                raise ValueError(f"{linea}: coordenadas duplicadas.")
            coordenadas.add((lat, lon))
            celdas.append(Celda(lat, lon, bloque, puntaje))
    if not celdas:
        raise ValueError(f"{ruta.name} no contiene predicciones.")
    return celdas


def leer_limite(ruta):
    """Carga polígonos GeoJSON WGS84 sin copiar atributos personales."""
    datos = json.loads(ruta.read_text(encoding="utf-8-sig"))
    if not isinstance(datos, dict):
        raise ValueError("El GeoJSON debe contener un objeto.")
    if "crs" in datos:
        raise ValueError("Reexporta el GeoJSON como EPSG:4326 sin un campo crs.")
    tipo = datos.get("type")
    if tipo == "FeatureCollection":
        items = datos.get("features")
    elif tipo == "Feature":
        items = [datos]
    elif tipo in ("Polygon", "MultiPolygon"):
        items = [{"type": "Feature", "geometry": datos}]
    else:
        raise ValueError("El límite debe ser Polygon, MultiPolygon o su capa GeoJSON.")
    if not isinstance(items, list) or not items:
        raise ValueError("El límite piloto no contiene geometrías.")

    features = []
    for item in items:
        if not isinstance(item, dict) or item.get("type") != "Feature":
            raise ValueError("Feature inválida en el límite.")
        g = item.get("geometry")
        if not isinstance(g, dict) or g.get("type") not in ("Polygon", "MultiPolygon"):
            raise ValueError("El límite solo admite polígonos.")
        coords = g.get("coordinates")
        poligonos = [coords] if g["type"] == "Polygon" else coords
        if not isinstance(poligonos, list) or not poligonos:
            raise ValueError("Polígono vacío.")
        salida = []
        for poligono in poligonos:
            if not isinstance(poligono, list) or not poligono:
                raise ValueError("Polígono sin anillos.")
            anillos = []
            for anillo in poligono:
                if not isinstance(anillo, list) or len(anillo) < 4:
                    raise ValueError("El anillo del polígono necesita cuatro posiciones.")
                puntos = []
                for par in anillo:
                    if not isinstance(par, list) or len(par) != 2:
                        raise ValueError("Usa pares [longitud, latitud] en WGS84.")
                    lon = numero(par[0], -180, 180, "longitud del límite")
                    lat = numero(par[1], -90, 90, "latitud del límite")
                    puntos.append([lon, lat])
                if puntos[0] != puntos[-1] or len({tuple(x) for x in puntos}) < 3:
                    raise ValueError("Anillo abierto o degenerado en el límite.")
                anillos.append(puntos)
            salida.append(anillos)
        features.append({
            "type": "Feature",
            "properties": {},
            "geometry": {
                "type": g["type"],
                "coordinates": salida[0] if g["type"] == "Polygon" else salida,
            },
        })
    return {"type": "FeatureCollection", "features": features}


def panel(celdas, limite):
    titulo = "Puntuaciones del modelo" if celdas else "Vista de referencia"
    chip = f"{len(celdas):,} celdas".replace(",", ".") if celdas else "Sin resultados"
    estado = (
        "Las celdas muestran la puntuación del modelo. Consulta sus fuentes y fechas en "
        "data/processed/metadata.md."
        if celdas else
        "Aún no hay predicciones disponibles. La marca indica solo Pamplona; no ubica la ladera."
    )
    borde = "Límite cargado · Verificar fuente y fecha en los metadatos." if limite else (
        "Límite de la ladera: pendiente de verificar."
    )
    guia = (
        '<div class="geo-scale" aria-hidden="true"></div>'
        '<div class="geo-scale-labels"><span>0</span><span>1</span></div>'
        '<p>Escala continua del modelo, sin umbrales oficiales. '
        'Las zonas sin puntos no se evaluaron.</p>' if celdas else
        '<p>No se muestran puntos, niveles de susceptibilidad ni un polígono inventado.</p>'
        if not limite else '<p>No se muestran puntos ni niveles de susceptibilidad.</p>'
    )
    return f"""<style>
    :root {{font-family:system-ui,-apple-system,sans-serif}}
    .geo-shell {{position:fixed;z-index:1000;left:0;top:0;bottom:0;width:min(348px,34vw);
      box-sizing:border-box;background:#f5f8f3;color:#173a39;overflow:auto;
      border-right:1px solid #c6d9d1;padding:24px 22px;line-height:1.45}}
    .geo-shell h1 {{font-size:30px;letter-spacing:-.055em;margin:1px 0 3px}}
    .geo-shell h2 {{font-size:19px;line-height:1.2;margin:12px 0 4px}}
    .geo-shell p {{font-size:13px;margin:7px 0 10px}}
    .geo-kicker {{display:block;font-size:11px;font-weight:750;letter-spacing:.14em;
      text-transform:uppercase;color:#306a65}}
    .geo-card {{border:1px solid #c6d9d1;border-radius:13px;background:#fff;
      padding:13px;margin:14px 0}}
    .geo-chip {{border-radius:20px;background:#e1eee8;color:#245655;padding:4px 8px;
      font-size:11px;font-weight:700}}
    .geo-disclaimer {{border-left:4px solid #af8240;padding:7px 9px;background:#fbf1dc}}
    .geo-scale {{height:8px;border-radius:12px;
      background:linear-gradient(90deg,#e2f3ed,#62b5a4,#00615b);margin-top:11px}}
    .geo-scale-labels {{display:flex;justify-content:space-between;font-size:11px}}
    .geo-shell a {{color:#155a54;text-underline-offset:2px}}
    .folium-map {{margin-left:min(348px,34vw);
      width:calc(100% - min(348px,34vw)) !important;}}
    @media(max-width:700px) {{
      .geo-shell {{right:0;bottom:auto;width:100%;max-height:38vh;padding:13px 16px;
        border-right:0;border-bottom:1px solid #c6d9d1}}
      .geo-shell h1 {{font-size:23px}}
      .geo-card {{margin:9px 0;padding:8px}}
      .folium-map {{margin-top:38vh;margin-left:0;width:100% !important;height:62vh !important}}
    }}
    </style>
    <aside class="geo-shell" aria-label="Estado e interpretación del mapa">
      <span class="geo-kicker">Feria de IA · Prototipo académico</span>
      <h1>GeoAlerta IA</h1>
      <p>Monteadentro · Pamplona, Norte de Santander</p>
      <section class="geo-card">
        <span class="geo-chip">{chip}</span>
        <h2>{titulo}</h2>
        <p>{estado}</p><p>{borde}</p>{guia}
      </section>
      <p class="geo-disclaimer"><strong>Uso educativo.</strong> No es una alerta oficial,
      una probabilidad de que ocurra pronto ni una declaración de seguridad.</p>
      <span class="geo-kicker">Fuentes de contexto</span>
      <p><a href="{PLAN}" target="_blank" rel="noopener noreferrer">Ubicación general · PDM de Pamplona</a><br>
      <a href="{SEGUIMIENTO}" target="_blank" rel="noopener noreferrer">Seguimiento municipal · I semestre de 2026, p. 83</a></p>
      <p>La cartografía base requiere conexión a Internet.</p>
      <noscript><p>Activa JavaScript para interactuar con el visor.</p></noscript>
    </aside>"""


def construir_mapa(celdas, limite=None):
    mapa = folium.Map(
        location=PAMPLONA, zoom_start=13, tiles=None, prefer_canvas=True,
        control_scale=True, max_zoom=19,
    )
    folium.TileLayer("OpenStreetMap", name="Cartografía base · OpenStreetMap").add_to(mapa)
    ref = folium.FeatureGroup(name="Referencia municipal", show=not celdas)
    folium.Marker(
        PAMPLONA,
        tooltip="Pamplona · referencia municipal aproximada",
        popup="Punto de referencia del municipio, no ubicación del deslizamiento.",
        icon=folium.Icon(color="darkgreen", icon="info-sign"),
    ).add_to(ref)
    ref.add_to(mapa)

    borde = None
    if limite:
        borde = folium.GeoJson(
            limite, name="Límite piloto aportado",
            style_function=lambda _: {
                "color": "#ac753d", "weight": 2, "dashArray": "5 3", "fillOpacity": 0.04,
            },
        ).add_to(mapa)

    puntos = None
    if celdas:
        escala = LinearColormap(["#e2f3ed", "#62b5a4", "#00615b"], vmin=0, vmax=1)
        datos = {"type": "FeatureCollection", "features": [
            {"type": "Feature",
             "geometry": {"type": "Point", "coordinates": [celda.lon, celda.lat]},
             "properties": {"bloque": escape(celda.bloque),
                            "puntaje": f"{celda.puntaje:.4f}",
                            "color": escala.rgb_hex_str(celda.puntaje)}
             } for celda in celdas
        ]}
        puntos = folium.GeoJson(
            datos, name="Celdas con puntuación",
            marker=folium.CircleMarker(radius=5, weight=1, color="#164a45", fill=True),
            style_function=lambda f: {"fillColor": f["properties"]["color"], "fillOpacity": .88},
            tooltip=folium.GeoJsonTooltip(
                fields=["bloque", "puntaje"], aliases=["Bloque:", "Puntuación:"],
            ),
        ).add_to(mapa)
    if borde or puntos:
        bounds = (borde or puntos).get_bounds()
        if borde and puntos:
            pb = puntos.get_bounds()
            bounds = [
                [min(bounds[0][i], pb[0][i]) for i in range(2)],
                [max(bounds[1][i], pb[1][i]) for i in range(2)],
            ]
        mapa.fit_bounds(bounds, padding=(24, 24), max_zoom=16)

    folium.LayerControl(collapsed=True).add_to(mapa)
    fig = mapa.get_root()
    fig.header.add_child(Element("<title>GeoAlerta IA | Visor de Monteadentro</title>"))
    fig.html.add_child(Element(panel(celdas, limite)))
    return mapa


def escribir_visor(predicciones, metadata, limite, salida, strict=False):
    if salida.suffix.lower() != ".html":
        raise ValueError("La salida debe tener extensión .html.")
    for entrada in (predicciones, metadata, limite):
        if entrada.resolve() == salida.resolve():
            raise ValueError("La ruta de salida no puede sobrescribir una entrada.")
    if not predicciones.is_file() and (strict or predicciones.exists()):
        raise ValueError(f"No se encontró un archivo de predicciones válido: {predicciones}")
    celdas = leer_predicciones(predicciones) if predicciones.is_file() else []
    if celdas and (
        not metadata.is_file() or not metadata.read_text(encoding="utf-8-sig").strip()
    ):
        raise ValueError("Se requiere metadata.md no vacío para mostrar predicciones.")
    if limite.exists() and not limite.is_file():
        raise ValueError("La ruta del límite GeoJSON no es un archivo.")
    poligono = leer_limite(limite) if limite.is_file() else None
    mapa = construir_mapa(celdas, poligono)
    salida.parent.mkdir(parents=True, exist_ok=True)
    html = mapa.get_root().render().replace("<html>", '<html lang="es">', 1)
    salida.write_text("\n".join(linea.rstrip() for linea in html.splitlines()) + "\n",
                      encoding="utf-8")
    return len(celdas)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--predictions", type=Path, default="data/processed/predictions.csv")
    parser.add_argument("--metadata", type=Path, default="data/processed/metadata.md")
    parser.add_argument("--boundary", type=Path, default="data/processed/pilot_boundary.geojson")
    parser.add_argument("--output", type=Path, default=SALIDA_PREDETERMINADA)
    parser.add_argument("--strict", action="store_true", help="exigir predicciones")
    args = parser.parse_args(argv)
    try:
        n = escribir_visor(
            args.predictions, args.metadata, args.boundary, args.output, args.strict,
        )
    except (OSError, ValueError, csv.Error, UnicodeError) as exc:
        parser.error(str(exc))
    print(f"{args.output}: {'vista de referencia, sin predicciones' if n == 0 else f'{n} celdas'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
