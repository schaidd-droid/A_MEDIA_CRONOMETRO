#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes v1.7.1 (Windows): trio Telão/Desligar/Blackout alinhado
à direita por monitor + blackout individual; mosaico com fila por
insert, troca de posição, desligar vertical (2/tela cheia) e
sequência de fotos 1-10s; 12 fundos abstratos do Monitor C.

Rodar: QT_QPA_PLATFORM=offscreen python test_v170.py
"""
import os
import shutil
import subprocess
import sys
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("HOME", "/tmp/amedia-test-home")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtCore import QPoint, Qt, QTimer  # noqa: E402
from PySide6.QtCore import QTimer
from PySide6.QtGui import QColor, QImage, QPainter  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

app = QApplication([])
import A_Media_Cronometro as C  # noqa: E402

fails = []


def check(name, cond, extra=""):
    print(("OK  " if cond else "FALHA ") + name
          + (f"  {extra}" if extra else ""), flush=True)
    if not cond:
        fails.append(name)


def pump(ms=300):
    end = time.time() + ms / 1000.0
    while time.time() < end:
        app.processEvents()
        QTest.qWait(10)


check("versão é 1.7.3", C.APP_VERSION == "1.7.3", C.APP_VERSION)
win = C.CronometroApp()
win.resize(1440, 900)
win.show()
pump(500)
host = win._controls_host
st = win.capture

# ---------- 1) trio alinhado à direita, mesmo tamanho ----------
trios = {
    "A crono": (win.btn_proj_crono, win.btn_off_crono,
                win.btn_blackout_crono),
    "A relógio": (win.btn_proj_clock, win.btn_off_clock,
                  win.btn_blackout_clock),
    "A juntos": (win.btn_proj_both, win.btn_off_both, win.btn_blackout),
    "B captura": (win.btn_proj_cap, win.btn_off_cap,
                  win.btn_cap_blackout),
    "C dia/data": (win.btn_proj_weekday, win.btn_off_weekday,
                   win.btn_weekday_blackout),
}
xs = set()
for name, btns in trios.items():
    bx = [b.mapTo(host, QPoint(0, 0)).x() for b in btns]
    bw = [b.width() for b in btns]
    bh = [b.height() for b in btns]
    by = [b.mapTo(host, QPoint(0, 0)).y() for b in btns]
    xs.update(bx)
    check(f"trio {name}: coluna alinhada, mesmo tamanho",
          len(set(bx)) == 1 and len(set(bw)) == 1 and len(set(bh)) == 1
          and by == sorted(by), f"x={bx} w={bw} h={bh}")
check("todos os trios na mesma coluna à direita", len(xs) == 1, str(xs))
check("sem rolagem horizontal em 1440x900",
      win._controls_scroll.horizontalScrollBar().maximum() == 0)

# ---------- blackout individual por monitor ----------
win.project("both")
win.project_capture()
win.project_weekday()
pump(200)
check("ABRIR: A+B+C projetados",
      bool(win.outputs) and bool(win.capture_outputs)
      and bool(win.weekday_outputs))
win.btn_blackout_crono.setChecked(True)   # blackout do A
pump(100)
check("blackout A escurece só A",
      all(w._blackout for w in win.outputs.values())
      and not any(w._blackout for w in win.capture_outputs.values())
      and not any(w._blackout for w in win.weekday_outputs.values()))
check("blackout A sincroniza botões do A + barra superior",
      win.btn_blackout.isChecked() and win.btn_blackout_clock.isChecked()
      and win.btn_studio_blackout.isChecked()
      and win.btn_blackout.text() == "Mostrar")
win.btn_cap_blackout.setChecked(True)     # blackout do B
win.btn_weekday_blackout.setChecked(True)  # blackout do C
pump(100)
check("blackouts B e C independentes",
      all(w._blackout for w in win.capture_outputs.values())
      and all(w._blackout for w in win.weekday_outputs.values()))
# reprojetar NÃO apaga blackout (bug antigo de B/C)
win.project_capture()
win.project_weekday()
win.project("both")
pump(100)
check("reprojetar preserva blackout de A/B/C",
      all(w._blackout for w in win.outputs.values())
      and all(w._blackout for w in win.capture_outputs.values())
      and all(w._blackout for w in win.weekday_outputs.values()))
# desligar só uma tela não mexe nas outras nem nos blackouts
win.toggle_screen_off("cap")
pump(100)
check("desligar tela B: B fecha, A/C seguem com blackout",
      not win.capture_outputs and bool(win.outputs)
      and bool(win.weekday_outputs)
      and all(w._blackout for w in win.outputs.values()))
win.toggle_screen_off("cap")  # religa
pump(100)
check("religar B volta com blackout do B",
      bool(win.capture_outputs)
      and all(w._blackout for w in win.capture_outputs.values()))
# barra superior serve o A
win.btn_studio_blackout.setChecked(False)
pump(100)
check("BLACKOUT superior desliga só o blackout do A",
      not win._blackout and win._cap_blackout and win.weekday_blackout
      and not any(w._blackout for w in win.outputs.values()))
win.btn_studio_start.click()
pump(50)
check("INICIAR superior roda o cronômetro do A", win.running)
win.btn_studio_pause.click()
win.btn_studio_reset.click()
pump(50)
check("PAUSAR/ZERAR superiores servem o A",
      not win.running and win.total_seconds == 0)
# FECHAR SAÍDAS fecha tudo e reseta blackouts; ABRIR religa tudo
win.close_all_outputs()
pump(100)
check("FECHAR SAÍDAS fecha A+B+C e reseta blackouts",
      not win.outputs and not win.capture_outputs
      and not win.weekday_outputs and not win._blackout
      and not win._cap_blackout and not win.weekday_blackout
      and win.isVisible())
win.open_all_outputs()
pump(150)
check("ABRIR SAÍDAS abre A+B+C",
      bool(win.outputs) and bool(win.capture_outputs)
      and bool(win.weekday_outputs))
win.close_all_outputs()
pump(100)

# ---------- 2) mosaico: fila, posição, desligar, fotos ----------
tmp = "/tmp/amedia-v170"
os.makedirs(tmp, exist_ok=True)
ffmpeg = shutil.which("ffmpeg")


def gen_video(name, color, dur=8.0, size="360x640"):
    path = os.path.join(tmp, name)
    if not ffmpeg:
        return None
    r = subprocess.run(
        [ffmpeg, "-y", "-f", "lavfi",
         "-i", f"color=c={color}:s={size}:r=24:d={dur}",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", path],
        capture_output=True)
    return path if r.returncode == 0 and os.path.isfile(path) else None


def gen_photo(name, color):
    img = QImage(400, 600, QImage.Format_RGB32)
    img.fill(QColor(color))
    path = os.path.join(tmp, name)
    img.save(path)
    return path


def canvas_color(x_frac, y_frac=0.5):
    img = st.mosaic_canvas
    if img is None or img.isNull():
        return QColor(0, 0, 0)
    return img.pixelColor(int(img.width() * x_frac),
                          int(img.height() * y_frac))


def is_red(c):
    return c.red() > 140 and c.green() < 110 and c.blue() < 110


def is_blue(c):
    return c.blue() > 120 and c.red() < 110


def is_green(c):
    return c.green() > 120 and c.red() < 110 and c.blue() < 110


v_red = gen_video("v_red.mp4", "red")
v_blue = gen_video("v_blue.mp4", "blue")
v_green = gen_video("v_green.mp4", "green")
p_mag = gen_photo("p_mag.png", "#FF00FF")
p_yel = gen_photo("p_yel.png", "#FFFF00")
p_cyan = gen_photo("p_cyan.png", "#00FFFF")

win.chk_mosaic.setChecked(True)
pump(200)
check("mosaico ligado, ordem/visível padrão",
      st.mosaic_on and st.mosaic_order == [0, 1, 2]
      and st.mosaic_visible == [True, True, True]
      and st.mosaic_space_w == [426, 426, 426])

if v_red and v_blue and v_green:
    # fila do insert 1: 2 vídeos em sequência+loop
    win._mosaic_load(0, v_red, play=True)
    pump(700)
    check("insert 1 mostra vídeo vermelho à esquerda",
          is_red(canvas_color(0.16)), canvas_color(0.16).name())
    added = win._mosaic_queue_add_paths(0, [v_blue])
    check("＋Fila adiciona e vira fila+loop",
          added == 1 and len(st.mosaic_queues[0]) == 2
          and st.mosaic_queue_modes[0] == "queue_loop")
    check("fila do insert 2 continua vazia (individual)",
          st.mosaic_queues[1] == [])
    win._mosaic_queue_step(0, 1)
    pump(700)
    check("⏭ da fila troca para o azul, índice 2/2",
          st.mosaic_queue_index[0] == 1
          and is_blue(canvas_color(0.16)), canvas_color(0.16).name())
    # fim de mídia avança e volta ao primeiro (loop da fila)
    win._mosaic_queue_advance(0)
    pump(700)
    check("fim da fila volta ao 1º (loop da fila)",
          st.mosaic_queue_index[0] == 0
          and is_red(canvas_color(0.16)), canvas_color(0.16).name())
    # insert 2 independente
    win._mosaic_load(1, v_green, play=True)
    pump(700)
    check("insert 2 verde no meio, insert 1 segue vermelho",
          is_green(canvas_color(0.5)) and is_red(canvas_color(0.16)),
          f"{canvas_color(0.5).name()} {canvas_color(0.16).name()}")
    check("áudio dos inserts nasce mutado",
          st.mosaic_muteds == [True, True])
    # trocar posição: foto vai para a esquerda
    win._mosaic_panel_set_paths([p_mag])
    pump(300)
    check("foto magenta à direita",
          canvas_color(0.83).red() > 180 and canvas_color(0.83).blue() > 180,
          canvas_color(0.83).name())
    win._mosaic_move_space(2, -1)
    win._mosaic_move_space(2, -1)
    pump(400)
    check("foto movida para a esquerda (ordem 2,0,1)",
          st.mosaic_order == [2, 0, 1]
          and canvas_color(0.16).red() > 180
          and is_red(canvas_color(0.5)) and is_green(canvas_color(0.83)),
          f"{canvas_color(0.16).name()} {canvas_color(0.5).name()} "
          f"{canvas_color(0.83).name()}")
    win._mosaic_move_space(2, 1)
    win._mosaic_move_space(2, 1)
    pump(400)
    check("foto de volta à direita", st.mosaic_order == [0, 1, 2]
          and is_red(canvas_color(0.16)))
    # desligar 1 vertical: 2 dividem a tela (639 cada)
    win._mosaic_set_visible(1, False)
    pump(500)
    check("desligar Vídeo 2: 2 verticais de 639px",
          st.mosaic_space_w[0] == 639 and st.mosaic_space_w[2] == 639
          and is_red(canvas_color(0.25))
          and canvas_color(0.75).red() > 180,
          f"{st.mosaic_space_w} {canvas_color(0.25).name()} "
          f"{canvas_color(0.75).name()}")
    # desligar outra: 1 em tela cheia (1278)
    win._mosaic_set_visible(2, False)
    pump(500)
    check("só Vídeo 1: tela cheia 1278px sem distorcer o canvas",
          st.mosaic_space_w[0] == 1278
          and st.mosaic_canvas.width() == 1278
          and is_red(canvas_color(0.5)), canvas_color(0.5).name())
    # não deixa desligar a última
    win._mosaic_set_visible(0, False)
    check("última vertical não desliga", st.mosaic_visible[0] is True)
    win._mosaic_set_visible(1, True)
    win._mosaic_set_visible(2, True)
    pump(500)
    check("religar todas volta a 426px cada",
          st.mosaic_space_w == [426, 426, 426]
          and is_red(canvas_color(0.16)) and is_green(canvas_color(0.5)))
else:
    print("AVISO ffmpeg indisponível — vídeos reais não testados")

# sequência de fotos 1-10s (timer real parado: tick manual)
win._mosaic_panel_timer.stop()
win._mosaic_panel_set_paths([p_mag, p_yel, p_cyan])
pump(200)
check("sequência com 3 fotos, começa na 1ª",
      len(st.mosaic_panel_paths) == 3 and st.mosaic_panel_index == 0)
win.spin_mosaic_panel_interval.setValue(1)
check("intervalo aceita 1s", st.mosaic_panel_interval == 1)
win.spin_mosaic_panel_interval.setValue(10)
check("intervalo aceita 10s", st.mosaic_panel_interval == 10)
win.spin_mosaic_panel_interval.setValue(1)
for _ in range(1):
    win._mosaic_panel_slideshow_tick()
pump(200)
check("foto avança sozinha após o intervalo",
      st.mosaic_panel_index == 1
      and canvas_color(0.83).red() > 180
      and canvas_color(0.83).green() > 180
      and canvas_color(0.83).blue() < 90, canvas_color(0.83).name())
win._mosaic_panel_seq_toggle()  # pausa
win._mosaic_panel_slideshow_tick()
check("sequência pausada não avança", st.mosaic_panel_index == 1)
win._mosaic_panel_seq_toggle()  # retoma
win._mosaic_panel_step(1)
pump(200)
check("⏭ foto vai para a 3ª (ciano)",
      st.mosaic_panel_index == 2 and canvas_color(0.83).blue() > 180
      and canvas_color(0.83).red() < 90, canvas_color(0.83).name())
win._mosaic_panel_set_paths([p_mag])
pump(200)
check("uma foto só = estática", len(st.mosaic_panel_paths) == 1)
win._mosaic_panel_slideshow_tick()
check("foto estática não avança", st.mosaic_panel_index == 0)

# fila 1x para no último; limpar fila mantém atual
if v_red and v_blue:
    win._mosaic_queue_clear(0)
    check("limpar fila mantém vídeo atual, modo um só",
          len(st.mosaic_queues[0]) == 1
          and st.mosaic_queue_modes[0] == "one"
          and st.mosaic_paths[0] is not None)

# ---------- 3) fundos abstratos do Monitor C ----------
check("12 fundos abstratos", len(C.BG_C_PATTERNS) == 12)
for code, _label in C.BG_C_PATTERNS:
    f1 = C._bg_c_abstract_frame(code, 5.0)
    f2 = C._bg_c_abstract_frame(code, 40.0)
    dark = 0
    lit = 0
    for y in range(0, f1.height(), 12):
        for x in range(0, f1.width(), 12):
            c = f1.pixelColor(x, y)
            lum = (c.red() + c.green() + c.blue()) / 3
            if lum < 12:
                dark += 1
            if lum > 25:
                lit += 1
    check(f"fundo {code}: preto dominante, desenho visível, anima",
          dark > lit and lit > 20 and f1 != f2,
          f"dark={dark} lit={lit}")
win.chk_bg_c_anim.setChecked(True)
pump(300)
check("fundo animado liga com timer ~15fps",
      win.bg_c_anim_on and win._bg_c_anim_timer.isActive()
      and win._bg_c_anim_timer.interval() == C.BG_C_DT_MS)
img = QImage(960, 540, QImage.Format_RGB32)
img.fill(QColor(0, 0, 0))
p = QPainter(img)
win.paint_weekday_scene(p, 960, 540)
p.end()
# escrita (dia) continua legível: há pixels claros do texto
bright = sum(1 for y in range(0, 540, 6) for x in range(0, 960, 6)
             if img.pixelColor(x, y).lightness() > 150)
check("escrita do Monitor C legível sobre o fundo", bright > 30,
      f"bright={bright}")
win.combo_bg_c_anim.setCurrentIndex(4)
pump(150)
check("troca de fundo pelo combo",
      win.bg_c_anim_kind == C.BG_C_PATTERNS[4][0])
win.slider_bg_c_anim.setValue(20)
check("discrição ajustável", win.bg_c_anim_intensity == 20)
win.chk_bg_c_anim.setChecked(False)
pump(100)
check("desligar fundo para o timer (custo zero)",
      not win.bg_c_anim_on and not win._bg_c_anim_timer.isActive())

# ---------- cena salva/restaura o estado novo ----------
state = win._collect_scene_state()
check("cena guarda filas/ordem/ligadas/fotos/fundo C",
      "mosaic_queues" in state and "mosaic_order" in state
      and "mosaic_visible" in state and "mosaic_panel_paths" in state
      and "bg_c_anim_kind" in state)

# ---------- layout estreito ----------
win.resize(1000, 700)
pump(400)
check("sem rolagem horizontal em 1000x700",
      win._controls_scroll.horizontalScrollBar().maximum() == 0,
      f"max={win._controls_scroll.horizontalScrollBar().maximum()}")

win.chk_mosaic.setChecked(False)
pump(200)
win._mosaic_engine_stop()
check("thread do motor para limpa", win._mosaic_thread is None)
for _timer in win.findChildren(QTimer):
    _timer.stop()
win._cap_engine_stop()
win._remote_stop()
win._force_quit = True
win.close()
pump(300)

print(flush=True)
if fails:
    print(f"{len(fails)} FALHA(S): {fails}", flush=True)
    os._exit(1)
print("TODOS OK", flush=True)
# teardown do Qt headless (threads do backend de mídia) aborta
# na saída mesmo com tudo OK; os checks já foram impressos.
os._exit(0)
