import json
import os
from pathlib import Path
import tempfile
import unittest

from geoalerta.viewer import HEADER, escribir_visor, leer_limite, leer_predicciones, main


class TestVisor(unittest.TestCase):
    def setUp(self):
        temporal = tempfile.TemporaryDirectory()
        self.addCleanup(temporal.cleanup)
        raiz = Path(temporal.name)
        self.csv = raiz / "predictions.csv"
        self.metadata = raiz / "metadata.md"
        self.limite = raiz / "pilot_boundary.geojson"
        self.salida = raiz / "geoalerta.html"

    def datos(self, *filas, header=HEADER):
        self.csv.write_text(",".join(header) + "\n" + "\n".join(filas), encoding="utf-8")

    def construir(self, strict=False):
        return escribir_visor(self.csv, self.metadata, self.limite, self.salida, strict)

    def test_contexto_no_inventa_predicciones(self):
        self.assertEqual(self.construir(), 0)
        html = self.salida.read_text(encoding="utf-8")
        self.assertIn("Vista de referencia", html)
        self.assertNotIn("Celdas con puntuación", html)
        self.assertIn("no ubica la ladera", html)

    def test_strict_sin_predicciones_falla(self):
        with self.assertRaisesRegex(ValueError, "predicciones"):
            self.construir(strict=True)
        self.assertFalse(self.salida.exists())

    def test_exige_metadata(self):
        self.datos("7.3700,-72.6500,PRUEBA,0.72")
        for crear_vacio in (False, True):
            if crear_vacio:
                self.metadata.write_text("  ", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "metadata"):
                self.construir()

    def test_dibuja_predicciones_y_leyenda_sin_exponer_metadata(self):
        self.datos("7.3700,-72.6500,PRUEBA,0.72", "7.38,-72.64,DOS,0.15")
        self.metadata.write_text("Contenido privado que no debe incrustarse", encoding="utf-8")
        self.assertEqual(self.construir(strict=True), 2)
        html = self.salida.read_text(encoding="utf-8")
        self.assertIn(r"Celdas con puntuaci\u00f3n", html)
        self.assertIn("0.7200", html)
        self.assertIn("sin umbrales oficiales", html)
        self.assertNotIn("Contenido privado", html)

    def test_rechaza_columnas_invalidas_y_archivo_vacio(self):
        self.datos("7.37,-72.65,PRUEBA,0.5", header=HEADER[1:])
        with self.assertRaisesRegex(ValueError, "Encabezado"):
            leer_predicciones(self.csv)
        self.datos()
        with self.assertRaisesRegex(ValueError, "no contiene"):
            leer_predicciones(self.csv)

    def test_rechaza_celdas_invalidas(self):
        for fila in ("-91,-72.65,B,0.4", "7.37,181,B,0.4",
                     "7.37,-72.65,B,nan", "7.37,-72.65,B,1.1",
                     "7.37,-72.65, ,0.4", "7.37,-72.65,B", "7.37,-72.65,B,0.4,0"):
            with self.subTest(fila=fila):
                self.datos(fila)
                with self.assertRaises(ValueError):
                    leer_predicciones(self.csv)

    def test_rechaza_coordenadas_duplicadas(self):
        self.datos("7.37,-72.65,B,0.1", "7.370,-72.650,A,0.4")
        with self.assertRaisesRegex(ValueError, "duplicadas"):
            leer_predicciones(self.csv)

    def test_los_valores_de_csv_no_insertan_html(self):
        self.datos("7.37,-72.65,<script>alert(1)</script>,0.4")
        self.metadata.write_text("Metadatos de prueba", encoding="utf-8")
        self.construir()
        self.assertNotIn("<script>alert(1)</script>", self.salida.read_text(encoding="utf-8"))

    def test_geojson_sin_atributos_del_proveedor(self):
        anillo = [[-72.65, 7.37], [-72.64, 7.37], [-72.64, 7.38], [-72.65, 7.37]]
        dato = {"type": "Feature", "geometry": {"type": "Polygon", "coordinates": [anillo]},
                "properties": {"privado": "no incrustarlo"}}
        self.limite.write_text(json.dumps(dato), encoding="utf-8")
        self.assertEqual(leer_limite(self.limite)["features"][0]["properties"], {})
        self.assertEqual(self.construir(), 0)
        html = self.salida.read_text(encoding="utf-8")
        self.assertIn(r"L\u00edmite piloto aportado", html)
        self.assertNotIn("no incrustarlo", html)
        dato["geometry"]["coordinates"][0][-1] = [-72.63, 7.38]
        self.limite.write_text(json.dumps(dato), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "abierto"):
            leer_limite(self.limite)

    def test_no_permite_escribir_sobre_las_entradas(self):
        with self.assertRaisesRegex(ValueError, "sobrescribir"):
            escribir_visor(self.salida, self.metadata, self.limite, self.salida)

    def test_cli_guarda_en_results_maps(self):
        anterior = Path.cwd()
        try:
            os.chdir(self.salida.parent)
            self.assertEqual(main([]), 0)
            self.assertTrue(Path("results/maps/geoalerta.html").is_file())
            self.assertFalse(Path("artifacts").exists())
        finally:
            os.chdir(anterior)
