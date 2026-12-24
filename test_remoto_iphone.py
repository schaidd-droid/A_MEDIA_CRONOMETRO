#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes do controle remoto do iPhone (v1.3.9, entregue na v1.4.0) — controle remoto do iPhone (página + API + QR).

Sobe o programa offscreen, busca a página/ícone/estado no servidor
local, envia comandos como o Safari do iPhone enviaria e confere o
estado. Também valida o QR code embutido (decodifica com OpenCV se
disponível) e o layout 1440x900 com o botão 📱 iPHONE no topo.

Rodar: QT_QPA_PLATFORM=offscreen python test_remoto_iphone.py
"""
import json
import os
import sys
import urllib.request

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("HOME", "/tmp/amedia-test-home")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtWidgets import QApplication  # noqa: E402

app = QApplication([])

import A_Media_Cronometro as C  # noqa: E402

fails = []


def check(name, cond, extra=""):
    print(("OK  " if cond else "FALHA ") + name + (f"  {extra}" if extra else ""))
    if not cond:
        fails.append(name)


# --- página: visual de app, sem recursos externos ---
html = C._REMOTE_HTML
for trecho in ("apple-mobile-web-app-capable", "apple-touch-icon",
               "A Media Cronômetro", "theme-color",
               "Adicionar à Tela de Início", "Enviar aviso", "Tempo pronto",
               "Tempo personalizado", "Blackout", "Regressiva"):
    check(f"página contém '{trecho}'", trecho in html)
externos = [t for t in ("http://", "https://", "//cdn", "googleapis")
            if t in html]
check("página sem recursos externos (funciona sem internet)",
      not externos, str(externos))
# v1.4.1: sem tela preta e universal — conteúdo visível sem JS,
# logo grande, aviso de conexão e JS ES5/XHR (sem sintaxe moderna)
for trecho in ('<img class="logo" src="/icon.png"', 'width="260"',
               "qualquer celular, qualquer navegador", "conectando",
               "mesma rede Wi-Fi", "XMLHttpRequest", "Adicionar à Tela de Início"):
    check(f"página universal contém '{trecho}'", trecho in html)
proibidos = [t for t in ("async ", "await ", "fetch(", "=>", "?.", "??",
                          "Object.assign", "classList", "display: grid",
                          "env(safe-area", "let ", "const ", "`")
             if t in html]
check("JS/CSS sem sintaxe incompatível com navegadores antigos",
      not proibidos, str(proibidos))
# v1.4.2: seção Aparência no celular (cores/fontes/idioma)
for trecho in ("Aparência", "Cor de fundo", "Cor do número",
               "Cor da escrita do aviso", "Tamanho das fontes",
               "Linguagem da escrita", 'type="color"', "Português",
               "English", "Español", "Français", "Deutsch", "Italiano",
               "data-target=\"bg_top\"", "data-target=\"bg_bottom\"",
               "2 cores (metade/metade)", "Cor de cima", "Cor de baixo",
               "data-target=\"number\"",
               "data-target=\"aviso\"", "fontNumberVal", "fontAvisoVal",
               "langAtual"):
    check(f"página aparência contém '{trecho}'", trecho in html)

# --- QR code embutido decodifica para o endereço certo ---
for url in ("http://192.168.0.10:8765", "http://192.168.100.100:8765"):
    m = C._qr_matrix(url)
    check(f"QR gera matriz p/ {url}", m is not None and len(m) >= 21)
    try:
        import cv2
        import numpy as np
        n, s, q = len(m), 10, 4
        img = np.full(((n + 2 * q) * s, (n + 2 * q) * s), 255, np.uint8)
        for y, row in enumerate(m):
            for x, dark in enumerate(row):
                if dark:
                    img[(y + q) * s:(y + q + 1) * s,
                        (x + q) * s:(x + q + 1) * s] = 0
        data = cv2.QRCodeDetector().detectAndDecode(img)[0]
        check(f"QR decodifica p/ {url}", data == url, data)
    except ImportError:
        print("     (OpenCV ausente: decodificação do QR não testada)")

# --- programa + servidor local de verdade ---
win = C.CronometroApp()
win.resize(1440, 900)
win.show()
app.processEvents()
check("janela visível em 1440x900", win.isVisible() and win.width() == 1440)
check("botão 📱 CELULAR no topo",
      getattr(win, "btn_studio_remote", None) is not None
      and win.btn_studio_remote.isVisible()
      and "CELULAR" in win.btn_studio_remote.text(),
      win.btn_studio_remote.text())
_pm = win.lbl_logo.pixmap()
check("logo do desktop maior (pixmap alto > 90px, antes 60px)",
      _pm is not None and not _pm.isNull() and _pm.height() > 90
      and win.lbl_logo.height() >= 100,
      f"pixmap {_pm.width()}x{_pm.height()} label {win.lbl_logo.width()}x{win.lbl_logo.height()}")
_hbar = win._controls_scroll.horizontalScrollBar()
check("sem rolagem horizontal dos controles em 1440x900",
      _hbar.maximum() == 0, f"max={_hbar.maximum()}")
win.resize(1000, 700)
app.processEvents()
check("sem rolagem horizontal dos controles em 1000x700",
      win._controls_scroll.horizontalScrollBar().maximum() == 0,
      f"max={win._controls_scroll.horizontalScrollBar().maximum()}")
win.resize(1440, 900)
app.processEvents()
check("versão 1.5.0", C.APP_VERSION == "1.5.0", C.APP_VERSION)
check("servidor do remoto subiu", bool(getattr(win, "_remote_url", "")),
      getattr(win, "_remote_url", ""))
base = f"http://127.0.0.1:{win._remote_port}"


def get(path):
    with urllib.request.urlopen(base + path, timeout=5) as r:
        return r.status, r.headers.get_content_type(), r.read()


def post(cmd):
    req = urllib.request.Request(
        base + "/api/cmd",
        data=json.dumps(cmd).encode(),
        headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=5) as r:
        return json.loads(r.read())


def state():
    return json.loads(get("/api/state")[2])


def cmd(c):
    post(c)
    win._remote_drain_queue()
    app.processEvents()
    return state()


status, ctype, body = get("/")
check("GET / serve a página", status == 200 and ctype == "text/html"
      and b"A Media" in body)
status, ctype, body = get("/icon.png")
check("GET /icon.png serve PNG 180x180", status == 200
      and body[:8] == b"\x89PNG\r\n\x1a\n" and len(body) > 1000,
      f"{len(body)} bytes")
s = state()
check("estado inicial tem relógio/nível/aviso",
      "clock" in s and "level" in s and "aviso_active" in s, str(s))

s = cmd({"cmd": "preset", "minutes": 5})
check("preset 5 min", s["total_seconds"] == 300 and s["text"] == "05:00", str(s))
s = cmd({"cmd": "mode", "value": "down"})
check("modo regressiva", s["count_down"] is True)
s = cmd({"cmd": "toggle"})
check("play pelo remoto", s["running"] is True)
s = cmd({"cmd": "toggle"})
check("pause pelo remoto", s["running"] is False)
s = cmd({"cmd": "add", "seconds": 60})
check("+1 min", s["total_seconds"] == 360, str(s["total_seconds"]))
s = cmd({"cmd": "sub", "seconds": 10})
check("-10 s", s["total_seconds"] == 350, str(s["total_seconds"]))
s = cmd({"cmd": "set", "minutes": 1, "seconds": 30})
check("tempo personalizado 1:30", s["total_seconds"] == 90
      and s["level"] == "warn", str(s))
s = cmd({"cmd": "set", "minutes": 0, "seconds": 45})
check("nível danger abaixo de 1 min", s["level"] == "danger", str(s))
s = cmd({"cmd": "aviso", "text": "Faltam 5 minutos"})
check("aviso enviado ao telão", s["aviso_active"] is True
      and s["aviso_text"] == "Faltam 5 minutos", str(s))
s = cmd({"cmd": "aviso_hide"})
check("aviso escondido", s["aviso_active"] is False)
s = cmd({"cmd": "blackout"})
check("blackout liga", s["blackout"] is True)
s = cmd({"cmd": "blackout"})
check("blackout desliga", s["blackout"] is False)
# esgotado: estado mostra excedente e +1 min limpa
win.expired_active = True
win.overtime_seconds = 75
s = state()
check("esgotado mostra +01:15", s["expired"] is True and s["text"] == "+01:15",
      str(s))
s = cmd({"cmd": "add", "seconds": 60})
check("+1 min após esgotar limpa o esgotado", s["expired"] is False, str(s))
s = cmd({"cmd": "reset"})
check("zerar volta ao preset", s["running"] is False, str(s))
# --- v1.4.2: aparência pelo celular (mecanismos reais) ---
s = state()
check("estado traz aparência atual",
      all(k in s for k in ("bg_color", "number_color", "aviso_color",
                           "font_number", "font_aviso", "aviso_lang",
                           "aviso_lang_name")), str(s))
s = cmd({"cmd": "color", "target": "bg", "value": "#112233"})
check("cor de fundo pelo celular",
      s["bg_color"] == "#112233" and win.bg_color_a == "#112233"
      and win.bg_color_a_bottom == "#112233" and win.bg_dual_a is False,
      str(s["bg_color"]))
# fundo 2 cores (metade/metade) e volta p/ 1 cor
s = cmd({"cmd": "color", "target": "bg_bottom", "value": "#224466"})
check("cor de baixo liga fundo 2 cores",
      s["bg_dual"] is True and s["bg_color"] == "#112233"
      and s["bg_color_bottom"] == "#224466"
      and win.bg_dual_a is True and win.chk_bg_dual_a.isChecked(),
      str(s))
s = cmd({"cmd": "color", "target": "bg_top", "value": "#AA0000"})
check("cor de cima no modo 2 cores não mexe na de baixo",
      s["bg_dual"] is True and s["bg_color"] == "#AA0000"
      and s["bg_color_bottom"] == "#224466", str(s))
s = cmd({"cmd": "bg_mode", "value": "single"})
check("volta p/ fundo 1 cor",
      s["bg_dual"] is False and s["bg_color"] == "#AA0000"
      and s["bg_color_bottom"] == "#AA0000"
      and win.bg_dual_a is False and not win.chk_bg_dual_a.isChecked(),
      str(s))
s = cmd({"cmd": "bg_mode", "value": "dual"})
check("botão 2 cores religa o dual",
      s["bg_dual"] is True and win.bg_dual_a is True, str(s))
s = cmd({"cmd": "color", "target": "bg_bottom", "value": "azul"})
check("cor de baixo inválida recusada",
      s["bg_color_bottom"] == "#AA0000" and s["bg_dual"] is True, str(s))
s = cmd({"cmd": "bg_mode", "value": "banana"})
check("modo de fundo inválido recusado", s["bg_dual"] is True)
s = cmd({"cmd": "bg_mode", "value": "single"})
check("fundo 1 cor p/ seguir o teste", s["bg_dual"] is False)
s = cmd({"cmd": "color", "target": "number", "value": "#ff8800"})
check("cor do número pelo celular",
      s["number_color"] == "#FF8800" and win.color_crono == "#FF8800"
      and win._user_color_crono == "#FF8800", str(s["number_color"]))
s = cmd({"cmd": "color", "target": "aviso", "value": "#00AAFF"})
check("cor do aviso pelo celular",
      s["aviso_color"] == "#00AAFF" and win.aviso_color == "#00AAFF",
      str(s["aviso_color"]))
antes = (win.bg_color_a, win.color_crono, win.aviso_color)
s = cmd({"cmd": "color", "target": "bg", "value": "vermelho"})
s = cmd({"cmd": "color", "target": "number", "value": "#12345"})
s = cmd({"cmd": "color", "target": "aviso", "value": "#GGGGGG"})
s = cmd({"cmd": "color", "target": "telhado", "value": "#000000"})
check("cores inválidas recusadas sem quebrar",
      (win.bg_color_a, win.color_crono, win.aviso_color) == antes,
      str(antes))
f0 = win.font_crono
s = cmd({"cmd": "font", "target": "number", "delta": 20})
check("fonte do número +20", s["font_number"] == f0 + 20
      and win.spin_font_crono.value() == f0 + 20, str(s["font_number"]))
s = cmd({"cmd": "font", "target": "number", "delta": -20})
check("fonte do número -20 volta", s["font_number"] == f0)
a0 = win.aviso_font
s = cmd({"cmd": "font", "target": "aviso", "delta": 10})
check("fonte do aviso +10", s["font_aviso"] == a0 + 10
      and win.spin_aviso_font.value() == a0 + 10, str(s["font_aviso"]))
s = cmd({"cmd": "font", "target": "aviso", "delta": -10})
check("fonte do aviso -10 volta", s["font_aviso"] == a0)
s = cmd({"cmd": "font", "target": "number", "value": 99999})
check("fonte do número respeita limite do controle",
      s["font_number"] == win.spin_font_crono.maximum(), str(s["font_number"]))
s = cmd({"cmd": "font", "target": "number", "value": f0})
s = cmd({"cmd": "font", "target": "aviso", "value": 1})
check("fonte do aviso respeita mínimo do controle",
      s["font_aviso"] == win.spin_aviso_font.minimum(), str(s["font_aviso"]))
s = cmd({"cmd": "font", "target": "aviso", "value": a0})
s = cmd({"cmd": "font", "target": "nada", "delta": 50})
check("fonte alvo inválido ignorado",
      win.font_crono == f0 and win.aviso_font == a0)
# idioma da escrita: aviso em português traduz pelo mecanismo existente
s = cmd({"cmd": "aviso", "text": "Obrigado"})
check("aviso pt antes da troca", s["aviso_text"] == "Obrigado", str(s))
s = cmd({"cmd": "aviso_lang", "value": "en"})
check("idioma do aviso vira English e traduz",
      s["aviso_lang"] == "en" and s["aviso_lang_name"] == "English"
      and win.aviso_lang == "en"
      and win.combo_aviso_lang.currentData() == "en"
      and s["aviso_text"].lower() == "thank you", str(s))
s = cmd({"cmd": "aviso_lang", "value": "xx"})
check("idioma inválido recusado", s["aviso_lang"] == "en"
      and win.aviso_lang == "en")
s = cmd({"cmd": "aviso_lang", "value": "pt"})
check("idioma volta p/ Português",
      s["aviso_lang"] == "pt" and s["aviso_lang_name"] == "Português"
      and win.combo_aviso_lang.currentData() == "pt", str(s))
s = cmd({"cmd": "aviso_hide"})

# comando inválido não derruba o servidor
try:
    req = urllib.request.Request(base + "/api/cmd", data=b"lixo",
                                 headers={"Content-Type": "application/json"},
                                 method="POST")
    urllib.request.urlopen(req, timeout=5)
    check("comando inválido retorna erro", False)
except urllib.error.HTTPError as e:
    check("comando inválido retorna erro", e.code == 400, str(e.code))
check("servidor continua de pé", state()["version"] == "1.5.0")

print()
if fails:
    print(f"{len(fails)} FALHA(S): {fails}")
    os._exit(1)
print("TODOS OK", flush=True)
os._exit(0)
