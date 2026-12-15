# -*- coding: utf-8 -*-
"""Pruebas unitarias para database.DatabaseManager.

Se ejecutan con:  python -m unittest -v   (o)   pytest -v
No requieren Kivy instalado: si falta, se usa un sustituto mínimo de kivy.app.App.
"""
import os
import sqlite3
import sys
import tempfile
import types
import unittest
from datetime import datetime
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import kivy.app  # noqa: F401
except ImportError:
    kivy_mod = types.ModuleType("kivy")
    app_mod = types.ModuleType("kivy.app")

    class _App:
        @staticmethod
        def get_running_app():
            raise RuntimeError("No hay app en ejecución")

    app_mod.App = _App
    kivy_mod.app = app_mod
    sys.modules["kivy"] = kivy_mod
    sys.modules["kivy.app"] = app_mod

import database  # noqa: E402
from database import DatabaseManager  # noqa: E402


class BaseDBTest(unittest.TestCase):
    """Crea un directorio temporal y simula App.get_running_app().user_data_dir."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.data_dir = self._tmp.name

        fake_app = types.SimpleNamespace(user_data_dir=self.data_dir)
        patcher = mock.patch.object(
            database.App, "get_running_app", return_value=fake_app
        )
        patcher.start()
        self.addCleanup(patcher.stop)

        self.db = DatabaseManager()

    def contar_filas(self):
        with sqlite3.connect(self.db.db_path) as conn:
            return conn.execute("SELECT COUNT(*) FROM historial").fetchone()[0]


class TestInicializacion(BaseDBTest):
    def test_crea_archivo_en_user_data_dir(self):
        esperado = os.path.join(self.data_dir, "proyecto_calculadora.db")
        self.assertEqual(self.db.db_path, esperado)
        self.assertTrue(os.path.exists(esperado))

    def test_nombre_de_base_personalizado(self):
        otra = DatabaseManager(db_name="otra.db")
        self.assertEqual(otra.db_path, os.path.join(self.data_dir, "otra.db"))
        self.assertTrue(os.path.exists(otra.db_path))

    def test_crea_tabla_historial_con_columnas_esperadas(self):
        with sqlite3.connect(self.db.db_path) as conn:
            columnas = [r[1] for r in conn.execute("PRAGMA table_info(historial)")]
        self.assertEqual(columnas, ["id", "operacion", "resultado", "fecha"])

    def test_crear_tabla_es_idempotente_y_no_borra_datos(self):
        self.db.guardar_calculo("1+1", "2")
        self.db.crear_tabla()
        self.db.crear_tabla()
        self.assertEqual(self.contar_filas(), 1)

    def test_sin_app_en_ejecucion_propaga_el_error(self):
        with mock.patch.object(
            database.App, "get_running_app", return_value=None
        ):
            with self.assertRaises(AttributeError):
                DatabaseManager()


class TestGuardarCalculo(BaseDBTest):
    def test_guarda_operacion_y_resultado(self):
        self.db.guardar_calculo("2+3", "5")
        with sqlite3.connect(self.db.db_path) as conn:
            fila = conn.execute(
                "SELECT operacion, resultado FROM historial"
            ).fetchone()
        self.assertEqual(fila, ("2+3", "5"))

    def test_fecha_tiene_formato_esperado_y_es_reciente(self):
        antes = datetime.now().replace(microsecond=0)
        self.db.guardar_calculo("1+1", "2")
        despues = datetime.now()
        fecha = self.db.obtener_historial()[0][2]
        parsed = datetime.strptime(fecha, "%Y-%m-%d %H:%M:%S")
        self.assertTrue(antes <= parsed <= despues)

    def test_id_autoincremental(self):
        for i in range(3):
            self.db.guardar_calculo(f"{i}+0", str(i))
        with sqlite3.connect(self.db.db_path) as conn:
            ids = [r[0] for r in conn.execute("SELECT id FROM historial ORDER BY id")]
        self.assertEqual(ids, [1, 2, 3])

    def test_caracteres_unicode_de_la_calculadora(self):
        self.db.guardar_calculo("7×8÷2", "28")
        op, res, _ = self.db.obtener_historial()[0]
        self.assertEqual((op, res), ("7×8÷2", "28"))

    def test_inyeccion_sql_se_guarda_como_texto(self):
        malicioso = "1'); DROP TABLE historial;--"
        self.db.guardar_calculo(malicioso, "0")
        self.assertEqual(self.contar_filas(), 1)
        self.assertEqual(self.db.obtener_historial()[0][0], malicioso)

    def test_operacion_none_viola_not_null(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.guardar_calculo(None, "1")
        self.assertEqual(self.contar_filas(), 0)

    def test_resultado_none_viola_not_null(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.guardar_calculo("1+1", None)
        self.assertEqual(self.contar_filas(), 0)

    def test_cadena_vacia_es_valida(self):
        # NOT NULL no impide cadenas vacías; este test documenta ese comportamiento.
        self.db.guardar_calculo("", "")
        self.assertEqual(self.contar_filas(), 1)

    def test_resultado_numerico_se_almacena_como_texto(self):
        self.db.guardar_calculo("1/3", 0.333333)
        resultado = self.db.obtener_historial()[0][1]
        self.assertEqual(float(resultado), 0.333333)

    def test_texto_muy_largo(self):
        larga = "9" * 10_000
        self.db.guardar_calculo(larga, larga)
        self.assertEqual(self.db.obtener_historial()[0][0], larga)


class TestObtenerHistorial(BaseDBTest):
    def test_historial_vacio_devuelve_lista_vacia(self):
        self.assertEqual(self.db.obtener_historial(), [])

    def test_devuelve_tuplas_de_tres_campos(self):
        self.db.guardar_calculo("1+1", "2")
        filas = self.db.obtener_historial()
        self.assertEqual(len(filas), 1)
        self.assertEqual(len(filas[0]), 3)
        self.assertEqual(filas[0][:2], ("1+1", "2"))

    def test_orden_del_mas_reciente_al_mas_antiguo(self):
        for i in range(1, 4):
            self.db.guardar_calculo(f"{i}+0", str(i))
        operaciones = [f[0] for f in self.db.obtener_historial()]
        self.assertEqual(operaciones, ["3+0", "2+0", "1+0"])

    def test_limite_por_defecto_es_20(self):
        for i in range(25):
            self.db.guardar_calculo(f"{i}+0", str(i))
        filas = self.db.obtener_historial()
        self.assertEqual(len(filas), 20)
        self.assertEqual(filas[0][0], "24+0")   # el más reciente
        self.assertEqual(filas[-1][0], "5+0")   # el vigésimo

    def test_limite_personalizado(self):
        for i in range(10):
            self.db.guardar_calculo(f"{i}+0", str(i))
        filas = self.db.obtener_historial(limite=3)
        self.assertEqual([f[0] for f in filas], ["9+0", "8+0", "7+0"])

    def test_limite_mayor_que_filas_existentes(self):
        self.db.guardar_calculo("1+1", "2")
        self.assertEqual(len(self.db.obtener_historial(limite=100)), 1)

    def test_limite_cero_devuelve_lista_vacia(self):
        self.db.guardar_calculo("1+1", "2")
        self.assertEqual(self.db.obtener_historial(limite=0), [])

    def test_limite_negativo_devuelve_todo(self):
        # En SQLite, LIMIT -1 significa "sin límite". Se documenta el comportamiento:
        # si no se desea, la función debería validar el argumento.
        for i in range(25):
            self.db.guardar_calculo(f"{i}+0", str(i))
        self.assertEqual(len(self.db.obtener_historial(limite=-1)), 25)

    def test_limite_no_numerico_lanza_error(self):
        with self.assertRaises(sqlite3.Error):
            self.db.obtener_historial(limite="abc")


class TestPersistencia(BaseDBTest):
    def test_datos_persisten_entre_instancias(self):
        self.db.guardar_calculo("5×5", "25")
        nueva = DatabaseManager()
        filas = nueva.obtener_historial()
        self.assertEqual(len(filas), 1)
        self.assertEqual(filas[0][:2], ("5×5", "25"))

    def test_bases_con_distinto_nombre_estan_aisladas(self):
        otra = DatabaseManager(db_name="otra.db")
        self.db.guardar_calculo("1+1", "2")
        self.assertEqual(otra.obtener_historial(), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
