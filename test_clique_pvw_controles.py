#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes da v1.4.3 — clique no PVW rola os controles até a seção.

Clique simples (sem arrastar) no Monitor A/B/C ou no cabeçalho do
monitor rola a coluna de controles da esquerda até a seção
correspondente, alinhada no topo, com destaque temporário.
Arrastar elemento NÃO rola os controles.

Rodar: QT_QPA_PLATFORM=offscreen python test_clique_pvw_controles.py
"""
import os
import sys
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("HOME", "/tmp/amedia-test-home")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtCore import QPoint, Qt  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

app = QApplication([])

import A_Media_Cronometro as C  # noqa: E402

fails = []


def check(name, cond, extra=""):
    print(("OK  " if cond else "FALHA ") + name + (f"  {extra}" if extra else ""))
    if not cond:
        fails.append(name)


def pump(ms=600):
    """Processa eventos por ~ms (animação de rolagem/destaque)."""
    end = time.time() + ms / 1000.0
    while time.time() < end:
        app.processEvents()
        QTest.qWait(10)


check("versão é 1.5.1", C.APP_VERSION == "1.5.1", C.APP_VERSION)

win = C.CronometroApp()
win.resize(1440, 900)
win.show()
pump(400)

check("título da janela mostra v1.5.1", "v1.5.1" in win.windowTitle(),
      win.windowTitle())

scroll = win._controls_scroll
bar = scroll.verticalScrollBar()
host = win._controls_host


def anchor_offset(key):
    """Distância (px) do início da seção ao topo visível dos controles."""
    anchor = win._pvw_section_anchor(key)
    y = anchor.mapTo(host, QPoint(0, 0)).y()
    return y - bar.value(), y


check("scroll dos controles tem faixa de rolagem", bar.maximum() > 200,
      f"max={bar.maximum()}")

# --- clique em cada PVW rola até a seção certa, alinhada no topo ---
for key, widget in (("b", win.preview_capture),
                    ("c", win.preview_compose),
                    ("a", win.preview)):
    bar.setValue(0 if key != "a" else bar.maximum())
    pump(100)
    QTest.mouseClick(widget, Qt.LeftButton, Qt.NoModifier,
                     widget.rect().center())
    pump(700)  # animação de 350 ms
    off, y = anchor_offset(key)
    check(f"clique PVW {key.upper()} alinha seção no topo",
          abs(off) <= 12, f"offset={off}px anchor_y={y} bar={bar.value()}")

# --- destaque aparece e some (~1,5 s) ---
bar.setValue(0)
pump(100)
QTest.mouseClick(win.preview_capture, Qt.LeftButton, Qt.NoModifier,
                 win.preview_capture.rect().center())
pump(700)
check("destaque dourado na seção B após clique",
      "#FFD23F" in win._section_b_header.styleSheet())
check("destaque dourado no cabeçalho do Monitor B",
      "#FFD23F" in win._pvw_panes["b"][1].styleSheet())
pump(1600)
check("destaque some depois de ~1,5 s",
      "#FFD23F" not in win._section_b_header.styleSheet()
      and "#FFD23F" not in win._pvw_panes["b"][1].styleSheet())

# --- clique no cabeçalho do monitor também navega ---
bar.setValue(0)
pump(100)
header_c = win._pvw_panes["c"][1]
QTest.mouseClick(header_c, Qt.LeftButton, Qt.NoModifier,
                 header_c.rect().center())
pump(700)
off, _y = anchor_offset("c")
check("clique no cabeçalho do Monitor C alinha seção C",
      abs(off) <= 12, f"offset={off}px bar={bar.value()}")

# --- arrastar NÃO rola os controles ---
bar.setValue(0)
pump(100)
w = win.preview
c0 = w.rect().center()
QTest.mousePress(w, Qt.LeftButton, Qt.NoModifier, c0)
QTest.mouseMove(w, c0 + QPoint(80, 40))
QTest.mouseMove(w, c0 + QPoint(140, 70))
pump(150)
check("durante o arrasto os controles não rolam", bar.value() == 0,
      f"bar={bar.value()}")
QTest.mouseRelease(w, Qt.LeftButton, Qt.NoModifier, c0 + QPoint(140, 70))
pump(700)
check("soltar após arrastar não rola os controles", bar.value() == 0,
      f"bar={bar.value()}")

# arrasto no PVW captura idem
w = win.preview_capture
c0 = w.rect().center()
QTest.mousePress(w, Qt.LeftButton, Qt.NoModifier, c0)
QTest.mouseMove(w, c0 + QPoint(-90, 50))
QTest.mouseRelease(w, Qt.LeftButton, Qt.NoModifier, c0 + QPoint(-90, 50))
pump(700)
check("arrastar no PVW B não rola os controles", bar.value() == 0,
      f"bar={bar.value()}")

# --- janela menor: seção C continua alinhando no topo ---
win.resize(1000, 700)
pump(400)
bar.setValue(0)
pump(100)
QTest.mouseClick(win.preview_compose, Qt.LeftButton, Qt.NoModifier,
                 win.preview_compose.rect().center())
pump(700)
off, _y = anchor_offset("c")
check("1000x700: clique PVW C alinha seção no topo",
      abs(off) <= 12, f"offset={off}px bar={bar.value()} max={bar.maximum()}")

print()
if fails:
    print(f"{len(fails)} FALHA(S): {fails}", flush=True)
    os._exit(1)
print("TODOS OS TESTES PASSARAM", flush=True)
# threads do app (remoto/câmera) seguram o processo offscreen
os._exit(0)
