
# -*- coding: utf-8 -*-
import os
import sqlite3
from datetime import datetime
from kivy.app import App


class DatabaseManager:
    def __init__(self, db_name="proyecto_calculadora.db"):
        self.db_path = os.path.join(
            App.get_running_app().user_data_dir,
            db_name
        )
        self.crear_tabla()

    def _conectar(self):
        return sqlite3.connect(self.db_path)

    def crear_tabla(self):
        with self._conectar() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS historial (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    operacion TEXT NOT NULL,
                    resultado TEXT NOT NULL,
                    fecha TEXT NOT NULL
                )
            """)

    def guardar_calculo(self, operacion, resultado):
        fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._conectar() as conn:
            conn.execute(
                """INSERT INTO historial
                (operacion, resultado, fecha)
                VALUES (?, ?, ?)""",
                (operacion, resultado, fecha)
            )

    def obtener_historial(self, limite=20):
        with self._conectar() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """SELECT operacion, resultado, fecha
                FROM historial
                ORDER BY id DESC LIMIT ?""",
                (limite,)
            )
            return cursor.fetchall()
