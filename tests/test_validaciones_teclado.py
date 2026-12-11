# coding=utf-8
"""Regresión de #89: Enter/Tab no deben convertir texto antes de validarlo.

``Validaciones.keyPressEvent`` usaba ``self.value()`` (que hace ``float``)
para decidir si el campo estaba vacío. Con texto no numérico, por ejemplo
"izuzu" en un campo de código, lanzaba::

    ValueError: could not convert string to float: 'izuzu'

antes de que ``valida()`` pudiera rechazarlo.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PyQt5.QtCore import QEvent, Qt
from PyQt5.QtGui import QKeyEvent
from PyQt5.QtWidgets import QApplication

_APP = None


def _app():
    global _APP
    _APP = QApplication.instance() or _APP or QApplication([])
    return _APP


def _tecla(key):
    return QKeyEvent(QEvent.KeyPress, key, Qt.NoModifier)


class _Foco:
    def __init__(self):
        self.llamadas = 0

    def setFocus(self):
        self.llamadas += 1


class _Consulta:
    def __init__(self, filas):
        self.filas = filas

    def where(self, *args, **kwargs):
        return self

    def dicts(self):
        return self.filas


class _Modelo:
    def __init__(self, filas):
        self.filas = filas

    def select(self):
        return _Consulta(self.filas)


class _Dialogo:
    """Búsqueda F2 que el usuario cancela."""

    lRetval = False
    ValorRetorno = ''

    def CargaDatos(self):
        pass

    def exec_(self):
        pass


@pytest.fixture()
def alertas(monkeypatch):
    from pyqt5libs.pyqt5libs import Ventanas

    registradas = []
    monkeypatch.setattr(
        Ventanas, 'showAlert', lambda *args, **kwargs: registradas.append(args)
    )
    return registradas


@pytest.fixture()
def campo():
    _app()
    from pyqt5libs.pyqt5libs.Validaciones import Validaciones

    control = Validaciones()
    control.modelo = _Modelo([])
    control.campoRetorno = object()
    control.proximoWidget = _Foco()
    return control


def test_enter_con_texto_no_numerico_no_convierte_y_conserva_el_foco(campo, alertas):
    campo.setText('izuzu')

    campo.keyPressEvent(_tecla(Qt.Key_Return))

    assert campo.HuboError is False
    assert campo.text() == 'izuzu'
    assert campo.proximoWidget.llamadas == 0
    assert alertas


def test_tab_con_texto_no_numerico_no_convierte_y_conserva_el_foco(campo, alertas):
    campo.setText('izuzu')

    campo.keyPressEvent(_tecla(Qt.Key_Tab))

    assert campo.HuboError is False
    assert campo.text() == 'izuzu'
    assert campo.proximoWidget.llamadas == 0
    assert alertas


def test_codigo_valido_avanza_el_foco(campo, alertas):
    campo.modelo = _Modelo([{'id': 10}])
    campo.setText('10')

    campo.keyPressEvent(_tecla(Qt.Key_Return))

    assert campo.HuboError is False
    assert campo.valido is True
    assert campo.proximoWidget.llamadas == 1
    assert not alertas


def test_enter_vacio_sin_busqueda_avanza_el_foco(campo, alertas):
    campo.modelo = None
    campo.campoRetorno = None

    campo.keyPressEvent(_tecla(Qt.Key_Return))

    assert campo.HuboError is False
    assert campo.proximoWidget.llamadas == 1


def test_busqueda_cancelada_conserva_el_foco_y_el_texto(campo, alertas):
    campo.setText('')
    campo.clasebusqueda = _Dialogo

    campo.keyPressEvent(_tecla(Qt.Key_Return))

    assert campo.HuboError is False
    assert campo.text() == ''
    assert campo.proximoWidget.llamadas == 0


def test_modo_texto_no_pasa_por_float(campo, alertas):
    campo.solo_numeros = False
    campo.setText('izuzu')

    campo.keyPressEvent(_tecla(Qt.Key_Return))

    assert campo.HuboError is False
    assert campo.text() == 'izuzu'
    assert campo.proximoWidget.llamadas == 1
