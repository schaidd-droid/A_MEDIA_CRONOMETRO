#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes v1.7.1 (Windows): sequência/loop do mosaico de verdade
(fim de mídia real via enum EndOfMedia + rede de segurança por
posição), nomes claros dos botões, 12 fundos coloridos do
Monitor C com velocidade ajustável e cor individual do dia,
da data e do relógio.

Rodar: QT_QPA_PLATFORM=offscreen python test_v171.py
"""
import os
import shutil
import subprocess
import sys
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("HOME", "/tmp/amedia-test-home")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtCore import QTimer
from PySide6.QtGui import QColor, QImage, QPainter  # noqa: E402
from PySide6.QtMultimedia import QMediaPlayer  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication, QPushButton  # noqa: E402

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


check("versão é 1.7.4", C.APP_VERSION == "1.7.4", C.APP_VERSION)
win = C.CronometroApp()
win.resize(1440, 900)
win.show()
pump(500)
st = win.capture
check("sem rolagem horizontal em 1440x900",
      win._controls_scroll.horizontalScrollBar().maximum() == 0)

# ---------- nomes claros ----------
combo = win._mosaic_combos_mode[0]
texts = [combo.itemText(j) for j in range(combo.count())]
check("nomes claros dos modos",
      texts[0] == "Somente um vídeo em loop"
      and "em loop na sequência" in texts[1]
      and "sem loop" in texts[2], str(texts))
btn_texts = [b.text() for b in win.findChildren(QPushButton)]
check("botão ＋ Vários vídeos existe",
      btn_texts.count("＋ Vários vídeos") == 2, str(btn_texts.count(
          "＋ Vários vídeos")))
check("checkbox loop com nome claro",
      win.chk_mosaic_loop.text() == "Repetir somente um vídeo (loop)")

# ---------- sequência real: fim avança, loop volta ----------
tmp = "/tmp/amedia-v171"
os.makedirs(tmp, exist_ok=True)
ffmpeg = shutil.which("ffmpeg")


def gen_video(name, color, dur=9.0):
    path = os.path.join(tmp, name)
    if not ffmpeg:
        return None
    r = subprocess.run(
        [ffmpeg, "-y", "-f", "lavfi",
         "-i", f"color=c={color}:s=360x640:r=24:d={dur}",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", path],
        capture_output=True)
    return path if r.returncode == 0 and os.path.isfile(path) else None


v_red = gen_video("v_red.mp4", "red")
v_blue = gen_video("v_blue.mp4", "blue")
v_green = gen_video("v_green.mp4", "green")

win.chk_mosaic.setChecked(True)
pump(200)
if v_red and v_blue and v_green:
    # Alan escolhe DOIS vídeos de uma vez na vertical 1
    added = win._mosaic_queue_add_paths(0, [v_red, v_blue])
    pump(700)
    check("dois vídeos escolhidos: sequência+loop ligada",
          added == 2 and len(st.mosaic_queues[0]) == 2
          and st.mosaic_queue_modes[0] == "queue_loop"
          and st.mosaic_queue_index[0] == 0
          and os.path.basename(st.mosaic_paths[0]) == "v_red.mp4")
    check("nome dinâmico: Dois vídeos em loop na sequência",
          win._mosaic_combos_mode[0].itemText(1)
          == "Dois vídeos em loop na sequência",
          win._mosaic_combos_mode[0].itemText(1))
    # FIM REAL do 1º vídeo (enum, como o Qt entrega no Windows;
    # a v1.7.1 quebrava aqui com int(status))
    old_player = win._mosaic_players[0]
    win._mosaic_on_status(0, QMediaPlayer.MediaStatus.EndOfMedia,
                          old_player)
    pump(700)
    check("fim do 1º vídeo avança para o 2º em sequência",
          st.mosaic_queue_index[0] == 1
          and os.path.basename(st.mosaic_paths[0]) == "v_blue.mp4"
          and st.mosaic_playing[0],
          f"idx={st.mosaic_queue_index[0]} path={st.mosaic_paths[0]}")
    # sinal velho/duplicado do player anterior não pula vídeo
    win._mosaic_on_status(0, QMediaPlayer.MediaStatus.EndOfMedia,
                          old_player)
    win._mosaic_on_position(0, 999999, old_player)
    pump(300)
    check("sinal duplicado do mesmo fim não pula",
          st.mosaic_queue_index[0] == 1,
          f"idx={st.mosaic_queue_index[0]} path={st.mosaic_paths[0]} "
          f"same_player={win._mosaic_players[0] is old_player}")
    # fim do 2º volta ao 1º (loop da sequência)
    win._mosaic_on_status(0, QMediaPlayer.MediaStatus.EndOfMedia,
                          win._mosaic_players[0])
    pump(700)
    check("fim do 2º volta ao 1º (loop na sequência)",
          st.mosaic_queue_index[0] == 0
          and os.path.basename(st.mosaic_paths[0]) == "v_red.mp4"
          and st.mosaic_playing[0])
    # rede de segurança: posição encostada na duração avança
    player = win._mosaic_players[0]
    dur = int(player.duration() or 0) if player else 0
    if dur >= 800:
        win._mosaic_on_position(0, dur - 50, win._mosaic_players[0])
        pump(700)
        check("rede de segurança por posição avança a sequência",
              st.mosaic_queue_index[0] == 1
              and os.path.basename(st.mosaic_paths[0]) == "v_blue.mp4")
    else:
        print(f"AVISO duração não sondada headless (dur={dur})")
    # três vídeos: nome vira Vários
    win._mosaic_queue_add_paths(0, [v_green])
    pump(300)
    check("três vídeos: nome Vários vídeos em loop na sequência",
          len(st.mosaic_queues[0]) == 3
          and win._mosaic_combos_mode[0].itemText(1)
          == "Vários vídeos em loop na sequência")
    # somente um vídeo em loop: fim reinicia o mesmo
    win._mosaic_load(1, v_green, play=True)
    pump(700)
    check("vertical 2: somente um vídeo em loop",
          st.mosaic_queue_modes[1] == "one"
          and len(st.mosaic_queues[1]) == 1)
    win._mosaic_on_status(1, QMediaPlayer.MediaStatus.EndOfMedia)
    pump(400)
    check("fim do vídeo único reinicia em loop",
          st.mosaic_playing[1]
          and os.path.basename(st.mosaic_paths[1]) == "v_green.mp4")
    check("áudio nasce mutado nas duas verticais",
          st.mosaic_muteds == [True, True])
else:
    print("AVISO ffmpeg indisponível — vídeos reais não testados")

# ---------- Monitor C: 12 fundos coloridos + velocidade ----------
check("12 fundos abstratos", len(C.BG_C_PATTERNS) == 12,
      str(len(C.BG_C_PATTERNS)))
check("combo lista os 12 fundos", win.combo_bg_c_anim.count() == 12)
for code, _label in C.BG_C_PATTERNS:
    f1 = C._bg_c_abstract_frame(code, 5.0)
    f2 = C._bg_c_abstract_frame(code, 40.0)
    dark = lit = 0
    hues = set()
    for y in range(0, f1.height(), 10):
        for x in range(0, f1.width(), 10):
            c = f1.pixelColor(x, y)
            lum = (c.red() + c.green() + c.blue()) / 3
            if lum < 12:
                dark += 1
            if lum > 25:
                lit += 1
                if c.saturation() > 90:
                    hues.add(int(c.hue() / 30))
    check(f"fundo {code}: preto dominante, colorido, anima",
          dark > lit and lit > 20 and len(hues) >= 3 and f1 != f2,
          f"dark={dark} lit={lit} matizes={len(hues)}")
check("velocidade padrão mais rápida (160%)",
      win.bg_c_anim_speed == 160
      and win.slider_bg_c_anim_speed.value() == 160)
win.slider_bg_c_anim_speed.setValue(300)
check("velocidade ajustável até 300%",
      win.bg_c_anim_speed == 300
      and win.lbl_bg_c_anim_speed.text() == "300%")
win.chk_bg_c_anim.setChecked(True)
pump(200)
t_a = win._bg_c_anim_time()
time.sleep(0.25)
t_b = win._bg_c_anim_time()
check("tempo visual anda ~3x com velocidade 300%",
      0.55 < (t_b - t_a) < 1.05, f"dt={t_b - t_a:.2f}")
win.slider_bg_c_anim_speed.setValue(50)
t_a = win._bg_c_anim_time()
time.sleep(0.25)
t_b = win._bg_c_anim_time()
check("velocidade 50% anda metade", 0.05 < (t_b - t_a) < 0.25,
      f"dt={t_b - t_a:.2f}")
win.slider_bg_c_anim_speed.setValue(160)

# ---------- cor individual dia / data / relógio ----------
check("botões de cor individual existem",
      win.btn_weekday_color.text() == "Cor do dia da semana"
      and win.btn_weekday_date_color.text() == "Cor da data"
      and win.btn_weekday_time_color.text() == "Cor do relógio")
win._set_weekday_part_color("day", "#FF0000")
win._set_weekday_part_color("date", "#00FF00")
win._set_weekday_part_color("time", "#0000FF")
check("cores individuais guardadas separadas",
      win.weekday_color == "#ff0000"
      and win.weekday_date_color == "#00ff00"
      and win.weekday_time_color == "#0000ff")
win.weekday_show_name = True
win.weekday_show_date = True
win.weekday_show_time = True
win.chk_bg_c_anim.setChecked(False)
pump(150)
img = QImage(960, 540, QImage.Format_RGB32)
img.fill(QColor(0, 0, 0))
p = QPainter(img)
win.paint_weekday_scene(p, 960, 540)
p.end()


def has_color(pred):
    return any(pred(img.pixelColor(x, y))
               for y in range(0, 540, 3) for x in range(0, 960, 3))


check("dia vermelho, data verde e relógio azul na cena",
      has_color(lambda c: c.red() > 180 and c.green() < 90
                and c.blue() < 90)
      and has_color(lambda c: c.green() > 180 and c.red() < 90
                    and c.blue() < 90)
      and has_color(lambda c: c.blue() > 180 and c.red() < 90
                    and c.green() < 90))
state = win._collect_scene_state()
check("cena guarda cores individuais + velocidade",
      state.get("weekday_date_color") == "#00ff00"
      and state.get("weekday_time_color") == "#0000ff"
      and state.get("bg_c_anim_speed") == 160)

# ---------- layout estreito ----------
win.resize(1000, 700)
pump(400)
check("sem rolagem horizontal em 1000x700",
      win._controls_scroll.horizontalScrollBar().maximum() == 0,
      f"max={win._controls_scroll.horizontalScrollBar().maximum()}")

win.chk_mosaic.setChecked(False)
win._mosaic_clear(0)
win._mosaic_clear(1)
pump(300)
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
