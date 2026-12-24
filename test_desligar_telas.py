#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes da v1.6.4 — botão independente de desligar cada tela.

Pedido do Alan (24/12/2026): "debaixo de cada botão de telão coloque
um botão independente de desligar aquela tela especifica, esse botão
pode ser amarelo claro e quando acionado ficar vermelho".

Rodar: QT_QPA_PLATFORM=offscreen python test_desligar_telas.py
"""
import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("HOME", "/tmp/amedia-test-home")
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


def vis(dct):
    return any(w.isVisible() for w in dct.values())


def is_yellow(btn):
    return "#FFE680" in btn.styleSheet() and "Desligar esta tela" in btn.text() \
        and not btn.isChecked()


def is_red(btn):
    return "#B71C1C" in btn.styleSheet() and "DESLIGADA" in btn.text() \
        and btn.isChecked()


check("versão é 1.6.4", C.APP_VERSION == "1.6.4", C.APP_VERSION)
win = C.CronometroApp()
win.resize(1440, 900)
win.show()
app.processEvents()
check("título mostra v1.6.4", "v1.6.4" in win.windowTitle(), win.windowTitle())

pairs = [("crono", win.btn_proj_crono, win.btn_off_crono),
         ("clock", win.btn_proj_clock, win.btn_off_clock),
         ("both", win.btn_proj_both, win.btn_off_both),
         ("cap", win.btn_proj_cap, win.btn_off_cap),
         ("weekday", win.btn_proj_weekday, win.btn_off_weekday)]
for key, proj, off in pairs:
    check(f"{key}: botão de desligar existe e nasce amarelo claro",
          is_yellow(off), off.text())
    check(f"{key}: botão de desligar fica DEBAIXO do botão de telão",
          off.mapTo(win, off.rect().topLeft()).y()
          > proj.mapTo(win, proj.rect().topLeft()).y())

# abrir tudo e desligar só a captura
win.btn_studio_open_outputs.click(); app.processEvents()
check("ABRIR SAÍDAS abre as 3 saídas",
      vis(win.outputs) and vis(win.weekday_outputs) and vis(win.capture_outputs))
win.btn_off_cap.click(); app.processEvents()
check("desligar captura fecha só a captura",
      win.capture_outputs == {} and vis(win.outputs) and vis(win.weekday_outputs))
check("botão da captura ficou VERMELHO", is_red(win.btn_off_cap), win.btn_off_cap.text())
check("outros botões seguem amarelos",
      all(is_yellow(b) for k, _, b in pairs if k != "cap"))
check("painel continua visível", win.isVisible())
win.btn_off_cap.click(); app.processEvents()
check("acionar de novo religa a captura", vis(win.capture_outputs))
check("botão da captura voltou ao amarelo", is_yellow(win.btn_off_cap))

# desligar só o dia da semana
win.btn_off_weekday.click(); app.processEvents()
check("desligar dia/data fecha só ele",
      win.weekday_outputs == {} and vis(win.outputs) and vis(win.capture_outputs))
check("botão dia/data VERMELHO", is_red(win.btn_off_weekday))
# religar pelo próprio botão -> Telão
win.btn_proj_weekday.click(); app.processEvents()
check("→ Telão religa a tela desligada", vis(win.weekday_outputs)
      and is_yellow(win.btn_off_weekday))

# cronômetro / relógio / juntos são independentes entre si
win.project("crono"); win.project("clock"); win.project("both")
app.processEvents()
check("três modos do Monitor A abertos",
      all(any(k.startswith(r + "_") for k in win.outputs)
          for r in ("crono", "clock", "both")))
win.btn_off_crono.click(); app.processEvents()
check("desligar só-cronômetro mantém relógio e juntos",
      not any(k.startswith("crono_") for k in win.outputs)
      and any(k.startswith("clock_") for k in win.outputs)
      and any(k.startswith("both_") for k in win.outputs))
check("botão só-cronômetro VERMELHO, relógio/juntos amarelos",
      is_red(win.btn_off_crono) and is_yellow(win.btn_off_clock)
      and is_yellow(win.btn_off_both))
win.btn_off_both.click(); app.processEvents()
check("desligar juntos mantém relógio",
      not any(k.startswith("both_") for k in win.outputs)
      and any(k.startswith("clock_") for k in win.outputs)
      and vis(win.capture_outputs) and vis(win.weekday_outputs))

# ABRIR SAÍDAS religa todas e volta os botões ao amarelo
win.btn_studio_open_outputs.click(); app.processEvents()
check("ABRIR SAÍDAS religa todas",
      vis(win.outputs) and vis(win.weekday_outputs) and vis(win.capture_outputs))
check("ABRIR SAÍDAS volta todos os botões ao amarelo",
      all(is_yellow(b) for _, _, b in pairs))

# FECHAR SAÍDAS fecha tudo e reseta os botões (não ficam vermelhos)
win.btn_off_cap.click(); app.processEvents()
check("captura desligada antes do FECHAR", is_red(win.btn_off_cap))
win.btn_studio_close_outputs.click(); app.processEvents()
check("FECHAR SAÍDAS fecha tudo",
      win.outputs == {} and win.weekday_outputs == {} and win.capture_outputs == {})
check("FECHAR SAÍDAS volta todos os botões ao amarelo",
      all(is_yellow(b) for _, _, b in pairs))
check("painel visível após FECHAR", win.isVisible())

# desligar sem nada projetado e religar projeta; um monitor só não quebra
win.btn_off_weekday.click(); app.processEvents()
check("desligar sem projetar marca VERMELHO sem crash", is_red(win.btn_off_weekday))
win.btn_off_weekday.click(); app.processEvents()
check("religar projeta a tela", vis(win.weekday_outputs) and is_yellow(win.btn_off_weekday))
check("um monitor só (offscreen) sem crash", len(app.screens()) >= 1)

# layout: botões do roteamento dentro da janela em 1440x900 e 1000x700
for w_, h_ in ((1440, 900), (1000, 700)):
    win.resize(w_, h_); app.processEvents()
    ok = True
    for key, proj, off in pairs[:3]:
        for b in (proj, off):
            tl = b.mapTo(win, b.rect().topLeft())
            if tl.x() < 0 or tl.x() + b.width() > win.width() + 2:
                ok = False
    check(f"roteamento sem corte horizontal em {w_}x{h_}", ok)
    win.grab().save(f"/tmp/desligar-telas-{w_}x{h_}.png")

print(flush=True)
if fails:
    print(f"{len(fails)} FALHA(S): {fails}", flush=True)
    os._exit(1)
print("TODOS OK", flush=True)
os._exit(0)
