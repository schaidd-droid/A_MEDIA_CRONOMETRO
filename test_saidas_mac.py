#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes da v1.3.8 — saída externa no Mac sem apagar o painel.

Cenário principal (confirmado pelo Alan): telão em tela ESTENDIDA —
MacBook 1440x900 (painel) + externa 1920x1080 (telão). A saída nunca
cobre a tela do painel por padrão; só com escolha explícita do operador
ou tela única (espelhamento), e aí com aviso.

Rodar: QT_QPA_PLATFORM=offscreen python test_saidas_mac.py
"""
import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication  # noqa: E402

app = QApplication([])

import A_Media_Cronometro as C  # noqa: E402

fails = []


def check(name, cond, extra=""):
    print(("OK  " if cond else "FALHA ") + name + (f"  {extra}" if extra else ""))
    if not cond:
        fails.append(name)


R = C.resolve_output_indices

# --- tela estendida: painel=0 (MacBook), telão=1 ---
check("padrão antigo (índice 0) redireciona p/ telão",
      R(0, 0, 2) == ([1], True, False), str(R(0, 0, 2)))
check("escolha do telão (índice 1) fica no telão",
      R(1, 0, 2) == ([1], False, False))
check("'todos' exclui o painel", R("all", 0, 2) == ([1], False, False))
check("escolha explícita do painel é respeitada e sinalizada",
      R(0, 0, 2, explicit=True) == ([0], False, True))
check("sem escolha (None) vai p/ telão", R(None, 0, 2) == ([1], True, False))
check("índice inválido vai p/ telão", R(9, 0, 2) == ([1], True, False))

# --- ordem invertida: telão=0, painel=1 (externa como principal) ---
check("painel=1: padrão 0 (telão) fica", R(0, 1, 2) == ([0], False, False))
check("painel=1: pedido no painel redireciona", R(1, 1, 2) == ([0], True, False))
check("painel=1: 'todos' exclui painel", R("all", 1, 2) == ([0], False, False))

# --- três telas ---
check("3 telas: 'todos' = 2 externas", R("all", 0, 3) == ([1, 2], False, False))
check("3 telas: padrão vai p/ 1ª externa", R(0, 0, 3) == ([1], True, False))

# --- tela única / espelhado (Qt vê 1 tela) ---
check("tela única: abre nela e sinaliza cobertura",
      R(0, 0, 1) == ([0], False, True))
check("tela única: 'todos' abre nela sinalizando",
      R("all", 0, 1) == ([0], False, True))
check("sem telas: nada abre", R(0, 0, 0) == ([], False, False))

# --- apresentação: no macOS nunca fullscreen nativo ---
import inspect  # noqa: E402

src = inspect.getsource(C.show_output_window)
check("darwin não usa showFullScreen",
      'sys.platform != "darwin"' in src and "showFullScreen" in src)
for cls in (C.OutputDisplay, C.WeekdayOutput, C.CaptureOutput):
    s = inspect.getsource(cls.show_on_screen)
    check(f"{cls.__name__}.show_on_screen delega ao helper",
          "show_output_window" in s and "showFullScreen" not in s)

# --- janela real offscreen 1440x900: layout sem regressão + combos ---
try:
    win = C.CronometroApp()
except Exception as e:
    print("instanciação falhou:", repr(e))
    win = None
check("janela principal instancia", win is not None)
if win is not None:
    win.resize(1440, 900)
    win.show()
    app.processEvents()
    check("janela visível em 1440x900", win.isVisible() and win.width() == 1440)
    for attr in ("combo_crono_mon", "combo_clock_mon", "combo_both_mon",
                 "combo_weekday_mon", "combo_cap_mon"):
        cb = getattr(win, attr, None)
        check(f"{attr} existe com itens", cb is not None and cb.count() >= 1,
              f"count={cb.count() if cb else '-'} data={cb.currentData() if cb else '-'}")
    # diagnóstico monta sem erro e cita o painel
    txt = win._outputs_diag_text("SAÍDAS ABERTAS")
    check("diagnóstico cita painel na tela do Mac",
          "painel na tela do Mac" in txt, txt)
    # abrir saídas (1 tela offscreen) não esconde o painel
    try:
        win.open_all_outputs()
        app.processEvents()
        check("painel continua visível após ABRIR SAÍDAS", win.isVisible())
        st = win.lbl_pvw_status.text()
        check("status mostra diagnóstico das saídas", "SAÍDAS ABERTAS" in st, st)
        # fechar saídas/janela pode travar offscreen (câmera/threads);
        # o processo sai via os._exit no fim do teste.
    except Exception as e:
        check("ABRIR SAÍDAS sem exceção", False, repr(e))

print()
if fails:
    print(f"{len(fails)} FALHA(S): {fails}")
    os._exit(1)
print("TODOS OK", flush=True)
# threads do app (remoto/câmera) seguram o processo offscreen
os._exit(0)
