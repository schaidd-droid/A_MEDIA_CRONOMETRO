#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes da v1.4.3 — botão ■ FECHAR SAÍDAS fecha TODAS as saídas.

Bug relatado pelo Alan (20/12/2026): "o botão fechar todas as saídas
não funciona". Causa: close_all_outputs fechava cronômetro/relógio e
dia da semana, mas NÃO a captura (capture_outputs) — a janela da
captura ficava aberta no telão após o clique.

Rodar: QT_QPA_PLATFORM=offscreen python test_fechar_saidas.py
"""
import os
import sys
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication  # noqa: E402

app = QApplication([])

import A_Media_Cronometro as C  # noqa: E402

fails = []


def check(name, cond, extra=""):
    print(("OK  " if cond else "FALHA ") + name + (f"  {extra}" if extra else ""),
          flush=True)
    if not cond:
        fails.append(name)


def visible_outputs(win):
    """Janelas de saída visíveis (dicionários + órfãs top-level)."""
    vis = []
    for dct in (win.outputs, win.weekday_outputs, win.capture_outputs):
        vis += [w for w in dct.values() if w.isVisible()]
    for w in QApplication.topLevelWidgets():
        if isinstance(w, (C.OutputDisplay, C.WeekdayOutput, C.CaptureOutput)) \
                and w.isVisible() and w not in vis:
            vis.append(w)
    return vis


check("versão é 1.5.0", C.APP_VERSION == "1.5.0", C.APP_VERSION)

win = C.CronometroApp()
win.resize(1440, 900)
win.show()
app.processEvents()
check("título da janela mostra v1.5.0", "v1.5.0" in win.windowTitle(),
      win.windowTitle())
check("painel visível no início", win.isVisible())

# --- abrir tudo pelo botão ABRIR SAÍDAS ---
win.btn_studio_open_outputs.click()
app.processEvents()
check("ABRIR SAÍDAS abre cronômetro", any(w.isVisible() for w in win.outputs.values()))
check("ABRIR SAÍDAS abre dia da semana",
      any(w.isVisible() for w in win.weekday_outputs.values()))
check("ABRIR SAÍDAS abre captura",
      any(w.isVisible() for w in win.capture_outputs.values()))
check("painel visível com saídas abertas", win.isVisible())

# --- fechar tudo pelo botão FECHAR SAÍDAS (o bug) ---
win.btn_studio_close_outputs.click()
app.processEvents()
check("FECHAR SAÍDAS esvazia outputs", win.outputs == {})
check("FECHAR SAÍDAS esvazia weekday_outputs", win.weekday_outputs == {})
check("FECHAR SAÍDAS esvazia capture_outputs", win.capture_outputs == {})
check("nenhuma janela de saída visível após FECHAR",
      visible_outputs(win) == [], str(visible_outputs(win)))
check("painel continua visível após FECHAR", win.isVisible())
check("status diz nada projetado",
      "nada projetado" in win.lbl_pvw_status.text(), win.lbl_pvw_status.text())
check("blackout desligado após FECHAR", win._blackout is False)

# nada reabre sozinho depois de um tempo (timers/refresh)
time.sleep(0.7)
app.processEvents()
check("saídas não reabrem sozinhas", visible_outputs(win) == [])

# --- abrir de novo depois de fechar ---
win.btn_studio_open_outputs.click()
app.processEvents()
check("ABRIR de novo reabre as 3 saídas",
      any(w.isVisible() for w in win.outputs.values())
      and any(w.isVisible() for w in win.weekday_outputs.values())
      and any(w.isVisible() for w in win.capture_outputs.values()))

# --- fechar também funciona com saídas abertas individualmente ---
win.btn_studio_close_outputs.click()
app.processEvents()
win.project_capture()
app.processEvents()
check("captura aberta individualmente",
      any(w.isVisible() for w in win.capture_outputs.values()))
win.btn_studio_close_outputs.click()
app.processEvents()
check("FECHAR fecha captura aberta individualmente",
      win.capture_outputs == {} and visible_outputs(win) == [])

# janela órfã (referência perdida) também fecha
orphan = C.CaptureOutput(win)
orphan.show()
app.processEvents()
check("órfã visível antes do FECHAR", orphan.isVisible())
win.close_all_outputs()
app.processEvents()
check("FECHAR fecha janela de saída órfã", not orphan.isVisible())
check("painel visível no fim", win.isVisible())

print(flush=True)
if fails:
    print(f"{len(fails)} FALHA(S): {fails}", flush=True)
    os._exit(1)
print("TODOS OK", flush=True)
os._exit(0)
