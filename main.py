# -*- coding: utf-8 -*-
from kivy.lang import Builder
from kivy.core.window import Window
from kivymd.app import MDApp
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton
from database import DatabaseManager

KV = '''
MDScreen:
    md_bg_color: 0.08, 0.07, 0.11, 1

    MDBoxLayout:
        orientation: "vertical"
        padding: dp(16)
        spacing: dp(10)
        size_hint: 1, 1

        MDBoxLayout:
            size_hint_y: None
            height: dp(48)
            orientation: "horizontal"

            MDLabel:
                text: "PROYECTO CALCULADORA"
                font_style: "H6"
                bold: True
                theme_text_color: "Custom"
                text_color: 1, 1, 1, 1
                valign: "center"
                size_hint_x: 1
                adaptive_height: True

            MDIconButton:
                icon: "history"
                theme_text_color: "Custom"
                size_hint_x: None
                width: dp(48)
                text_color: 0.65, 0.55, 0.98, 1
                on_release: app.mostrar_historial()

        MDBoxLayout:
            orientation: "vertical"
            size_hint_y: 0.22
            padding: [dp(12), dp(8)]
            spacing: dp(4)

            MDLabel:
                id: lbl_operacion
                text: ""
                halign: "right"
                font_style: "H5"
                theme_text_color: "Custom"
                text_color: 0.72, 0.70, 0.80, 1

            MDLabel:
                id: lbl_resultado
                text: "0"
                halign: "right"
                font_style: "H2"
                bold: True
                theme_text_color: "Custom"
                text_color: 1, 1, 1, 1

        MDGridLayout:
            cols: 4
            spacing: dp(10)
            size_hint_y: 0.78

            MDRaisedButton:
                text: "AC"
                font_size: "20sp"
                size_hint: 1, 1
                md_bg_color: 0.17, 0.16, 0.24, 1
                on_release: app.limpiar()

            MDRaisedButton:
                text: "DEL"
                font_size: "18sp"
                size_hint: 1, 1
                md_bg_color: 0.17, 0.16, 0.24, 1
                on_release: app.borrar_ultimo()

            MDRaisedButton:
                text: "%"
                font_size: "20sp"
                size_hint: 1, 1
                md_bg_color: 0.17, 0.16, 0.24, 1
                on_release: app.agregar_caracter("%")

            MDRaisedButton:
                text: "÷"
                font_size: "24sp"
                size_hint: 1, 1
                md_bg_color: 0.45, 0.35, 0.85, 1
                on_release: app.agregar_caracter("÷")

            MDRaisedButton:
                text: "7"
                font_size: "22sp"
                size_hint: 1, 1
                md_bg_color: 0.14, 0.13, 0.20, 1
                on_release: app.agregar_caracter("7")

            MDRaisedButton:
                text: "8"
                font_size: "22sp"
                size_hint: 1, 1
                md_bg_color: 0.14, 0.13, 0.20, 1
                on_release: app.agregar_caracter("8")

            MDRaisedButton:
                text: "9"
                font_size: "22sp"
                size_hint: 1, 1
                md_bg_color: 0.14, 0.13, 0.20, 1
                on_release: app.agregar_caracter("9")

            MDRaisedButton:
                text: "×"
                font_size: "24sp"
                size_hint: 1, 1
                md_bg_color: 0.45, 0.35, 0.85, 1
                on_release: app.agregar_caracter("×")

            MDRaisedButton:
                text: "4"
                font_size: "22sp"
                size_hint: 1, 1
                md_bg_color: 0.14, 0.13, 0.20, 1
                on_release: app.agregar_caracter("4")

            MDRaisedButton:
                text: "5"
                font_size: "22sp"
                size_hint: 1, 1
                md_bg_color: 0.14, 0.13, 0.20, 1
                on_release: app.agregar_caracter("5")

            MDRaisedButton:
                text: "6"
                font_size: "22sp"
                size_hint: 1, 1
                md_bg_color: 0.14, 0.13, 0.20, 1
                on_release: app.agregar_caracter("6")

            MDRaisedButton:
                text: "-"
                font_size: "24sp"
                size_hint: 1, 1
                md_bg_color: 0.45, 0.35, 0.85, 1
                on_release: app.agregar_caracter("-")

            MDRaisedButton:
                text: "1"
                font_size: "22sp"
                size_hint: 1, 1
                md_bg_color: 0.14, 0.13, 0.20, 1
                on_release: app.agregar_caracter("1")

            MDRaisedButton:
                text: "2"
                font_size: "22sp"
                size_hint: 1, 1
                md_bg_color: 0.14, 0.13, 0.20, 1
                on_release: app.agregar_caracter("2")

            MDRaisedButton:
                text: "3"
                font_size: "22sp"
                size_hint: 1, 1
                md_bg_color: 0.14, 0.13, 0.20, 1
                on_release: app.agregar_caracter("3")

            MDRaisedButton:
                text: "+"
                font_size: "24sp"
                size_hint: 1, 1
                md_bg_color: 0.45, 0.35, 0.85, 1
                on_release: app.agregar_caracter("+")

            MDRaisedButton:
                text: "+/-"
                font_size: "20sp"
                size_hint: 1, 1
                md_bg_color: 0.14, 0.13, 0.20, 1
                on_release: app.cambiar_signo()

            MDRaisedButton:
                text: "0"
                font_size: "22sp"
                size_hint: 1, 1
                md_bg_color: 0.14, 0.13, 0.20, 1
                on_release: app.agregar_caracter("0")

            MDRaisedButton:
                text: "."
                font_size: "22sp"
                size_hint: 1, 1
                md_bg_color: 0.14, 0.13, 0.20, 1
                on_release: app.agregar_caracter(".")

            MDRaisedButton:
                text: "="
                font_size: "24sp"
                size_hint: 1, 1
                md_bg_color: 0.58, 0.48, 0.98, 1
                on_release: app.calcular()
'''


class ProyectoCalculadoraApp(MDApp):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db = DatabaseManager()
        self.expresion = ""
        self.recien_calculado = False
        self.dialogo = None

    def build(self):
        self.theme_cls.theme_style = "Dark"
        self.theme_cls.primary_palette = "DeepPurple"
        return Builder.load_string(KV)

    def agregar_caracter(self, char):
        operadores = ["+", "-", "×", "÷", "%"]

        if self.recien_calculado:
            if char in operadores:
                self.expresion = self.root.ids.lbl_resultado.text
            else:
                self.expresion = ""
            self.recien_calculado = False
            self.root.ids.lbl_resultado.text = "0"

        if self.expresion and self.expresion[-1] in operadores and char in operadores:
            self.expresion = self.expresion[:-1] + char
        else:
            if self.expresion == "" and char in operadores:
                self.expresion = "0" + char
            else:
                self.expresion += char

        self.root.ids.lbl_operacion.text = self.expresion

    def limpiar(self):
        self.expresion = ""
        self.recien_calculado = False
        self.root.ids.lbl_operacion.text = ""
        self.root.ids.lbl_resultado.text = "0"

    def borrar_ultimo(self):
        if self.recien_calculado:
            self.limpiar()
            return
        self.expresion = self.expresion[:-1]
        self.root.ids.lbl_operacion.text = self.expresion

    def cambiar_signo(self):
        if not self.expresion:
            return
        if self.expresion.startswith("-"):
            self.expresion = self.expresion[1:]
        else:
            self.expresion = "-" + self.expresion
        self.root.ids.lbl_operacion.text = self.expresion

    def calcular(self):
        if not self.expresion:
            return
        try:
            formula = (
                self.expresion.replace("×", "*")
                .replace("÷", "/")
                .replace("%", "/100")
            )
            resultado = eval(formula)

            if isinstance(resultado, float) and resultado.is_integer():
                resultado = int(resultado)
            elif isinstance(resultado, float):
                resultado = round(resultado, 6)

            texto_resultado = str(resultado)
            self.root.ids.lbl_operacion.text = f"{self.expresion} ="
            self.root.ids.lbl_resultado.text = texto_resultado
            self.db.guardar_calculo(self.expresion, texto_resultado)
            self.expresion = texto_resultado
            self.recien_calculado = True

        except Exception:
            self.root.ids.lbl_resultado.text = "Error"
            self.expresion = ""
            self.recien_calculado = False

    def mostrar_historial(self):
        filas = self.db.obtener_historial()
        if filas:
            contenido = "\n".join([f"{op} = {res} ({fecha})" for op, res, fecha in filas])
        else:
            contenido = "Sin cálculos guardados."

        self.dialogo = MDDialog(
            title="Historial de cálculos",
            text=contenido,
            buttons=[
                MDFlatButton(
                    text="CERRAR",
                    on_release=lambda x: self.dialogo.dismiss()
                )
            ],
        )
        self.dialogo.open()


if __name__ == "__main__":
    ProyectoCalculadoraApp().run()