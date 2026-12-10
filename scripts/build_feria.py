"""Genera la vista de feria de GeoAlerta, sin servidor ni paquetes externos."""
from argparse import ArgumentParser
from base64 import b64encode
from csv import DictReader
from hashlib import sha256
from json import dumps, loads
from math import isfinite
from pathlib import Path
from re import fullmatch
from struct import Struct

HEADER = ("latitude", "longitude", "block_id", "elevation", "slope", "ndvi", "ndmi", "bsi")
CELL = Struct("<HHHHhhh")
MARKER = "__GEOALERTA_PAYLOAD__"
GRID_BOX = (-72.70, 7.30, -72.63, 7.39)
ROOT = Path(__file__).resolve().parents[1]


def coordinates(value):
    lon, lat = (float(v) for v in value)
    x0, y0, x1, y1 = GRID_BOX
    if not (x0 <= lon <= x1 and y0 <= lat <= y1):
        raise ValueError("Coordenada fuera del área de Monteadentro.")
    return lon, lat


def signed_area(ring):
    x0, y0 = ring[0]
    return 0.5 * sum(
        (a[0] - x0) * (b[1] - y0) - (b[0] - x0) * (a[1] - y0)
        for a, b in zip(ring, ring[1:])
    )


def inside_ring(pt, ring):
    x, y = pt
    inside = False
    for (ax, ay), (bx, by) in zip(ring, ring[1:]):
        if (ay > y) != (by > y) and x < ax + (bx - ax) * (y - ay) / (by - ay):
            inside = not inside
    return inside


def boundary(path):
    raw = loads(path.read_text(encoding="utf-8-sig"))
    features = raw.get("features", [])
    if raw.get("type") != "FeatureCollection" or not features or raw.get("crs") is not None:
        raise ValueError("Se requiere un límite GeoJSON FeatureCollection en WGS84.")
    polygons = []
    for f in features:
        g = f.get("geometry", {})
        if g.get("type") not in {"Polygon", "MultiPolygon"}:
            raise ValueError("El límite debe ser poligonal.")
        parts = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
        for part in parts:
            rings = [[coordinates(p) for p in r] for r in part]
            if not rings or any(len(r) < 4 or r[0] != r[-1] or abs(signed_area(r)) < 1e-12 for r in rings):
                raise ValueError("El límite contiene un anillo abierto o degenerado.")
            polygons.append(rings)
    return polygons


def build(grid, extent, candidates, ref, template):
    polygons = boundary(extent)
    pts = [p for poly in polygons for ring in poly for p in ring]
    bounds = [min(p[0] for p in pts), min(p[1] for p in pts),
              max(p[0] for p in pts), max(p[1] for p in pts)]
    origin = [round(bounds[0] * 1e6), round(bounds[1] * 1e6)]
    packed, centers, blocks = bytearray(), set(), set()
    with grid.open(encoding="utf-8-sig", newline="") as source:
        r = DictReader(source, strict=True)
        if tuple(r.fieldnames or ()) != HEADER:
            raise ValueError("Encabezado inesperado en grid.csv.")
        for row in r:
            if None in row or any(row[k] in (None, "") for k in HEADER):
                raise ValueError(f"Fila {r.line_num}: faltan datos de observación.")
            lon, lat = coordinates((row["longitude"], row["latitude"]))
            xy = (round(lon * 1e6) - origin[0], round(lat * 1e6) - origin[1])
            if xy in centers:
                raise ValueError(f"Fila {r.line_num}: centro duplicado.")
            if not any(inside_ring((lon, lat), poly[0]) and
                       not any(inside_ring((lon, lat), r) for r in poly[1:]) for poly in polygons):
                raise ValueError(f"Fila {r.line_num}: centro fuera del polígono.")
            v = [float(row[k]) for k in HEADER[3:]]
            if not all(isfinite(n) for n in v) or not (
                0 <= v[0] <= 6553.5 and 0 <= v[1] <= 90 and all(-1 <= n <= 1 for n in v[2:])
            ):
                raise ValueError(f"Fila {r.line_num}: valores fuera de rango.")
            block = row["block_id"].strip()
            if not block:
                raise ValueError(f"Fila {r.line_num}: bloque vacío.")
            packed += CELL.pack(*xy, round(v[0] * 10), round(v[1] * 100),
                                *(round(n * 10000) for n in v[2:]))
            centers.add(xy)
            blocks.add(block)
    if not centers or not candidates >= len(centers):
        raise ValueError("El total de centros candidatos es menor que la cuadrícula válida o no hay celdas.")
    if not fullmatch(r"[a-f0-9]{40}", ref):
        raise ValueError("Indica un SHA de 40 caracteres para las fuentes.")
    content = template.read_text(encoding="utf-8")
    if content.count(MARKER) != 1:
        raise ValueError("La plantilla debe contener exactamente un marcador de datos.")
    payload = {
        "bounds": bounds, "origin": origin, "polygons": polygons,
        "count": len(centers), "candidates": candidates, "blocks": len(blocks),
        "ref": ref, "cells": b64encode(packed).decode("ascii"),
        "sha256": {p.name: sha256(p.read_bytes()).hexdigest() for p in (grid, extent)},
    }
    return content.replace(MARKER, dumps(payload, ensure_ascii=True, separators=(",", ":")))


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("--grid", required=True, type=Path)
    p.add_argument("--boundary", required=True, type=Path)
    p.add_argument("--centros-candidatos", required=True, type=int)
    p.add_argument("--source-ref", required=True)
    p.add_argument("--template", type=Path, default=ROOT / "web" / "feria.template.html")
    p.add_argument("--output", type=Path, default=ROOT / "results" / "maps" / "geoalerta-feria.html")
    a = p.parse_args()
    if a.output.suffix != ".html" or a.output.name.lower() in {"geoalerta.html", "geoalerta-resultados.html"}:
        p.error("Usa un HTML separado de los mapas de referencia y de resultados.")
    if a.output.resolve() in {path.resolve() for path in (a.grid, a.boundary, a.template)}:
        p.error("La salida no puede sobrescribir una entrada.")
    try:
        rendered = build(a.grid, a.boundary, a.centros_candidatos, a.source_ref, a.template)
        a.output.parent.mkdir(parents=True, exist_ok=True)
        a.output.write_text(rendered, encoding="utf-8")
    except (OSError, ValueError, KeyError, TypeError) as exc:
        p.error(str(exc))
    print(f"Vista de feria: {a.output} ({len(rendered.encode('utf-8')):,} bytes)")


if __name__ == "__main__":
    main()
