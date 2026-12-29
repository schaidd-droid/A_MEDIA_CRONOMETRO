#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes v1.8.0 (Windows): sequência/loop do mosaico tocando
vídeos REAIS curtos até o fim (sem sinal simulado), watchdog
de posição/wrap, câmera/vídeo da captura pelo motor (slot 0,
redução por planos), dígitos do Monitor B iguais ao principal
e botões de cor do Monitor C juntos/visíveis no topo.

Rodar: QT_QPA_PLATFORM=offscreen python test_v172.py
"""
import os
import shutil
import subprocess
import sys
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("HOME", "/tmp/amedia-test-home")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtMultimedia import QMediaPlayer, QVideoFrame  # noqa: E402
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


check("versão é 1.8.0", C.APP_VERSION == "1.8.0", C.APP_VERSION)
win = C.CronometroApp()
win.resize(1440, 900)
win.show()
pump(600)
st = win.capture
check("sem rolagem horizontal em 1440x900",
      win._controls_scroll.horizontalScrollBar().maximum() == 0)

# ---------- dígitos B = principal ----------
win._adapt_layout_to_size()
pump(200)
main = [win.dig_min_dez, win.dig_min_uni,
        win.dig_seg_dez, win.dig_seg_uni]
cap = [win.dig_cap_min_dez, win.dig_cap_min_uni,
       win.dig_cap_seg_dez, win.dig_cap_seg_uni]
check("dígitos Monitor B mesmo tamanho do principal",
      all(c.size() == m.size() for c, m in zip(cap, main)),
      f"cap={cap[0].size()} main={main[0].size()}")
check("dígitos Monitor B mesma fonte do principal",
      all(c._font_px == m._font_px for c, m in zip(cap, main)),
      f"cap={cap[0]._font_px} main={main[0]._font_px}")
check("separador B mesmo tamanho do principal",
      win._sep_cap_colon.size() == win._sep_colon.size(),
      f"cap={win._sep_cap_colon.size()} main={win._sep_colon.size()}")

# ---------- cores C juntas e visíveis ----------
btns = [win.btn_weekday_color, win.btn_weekday_date_color,
        win.btn_weekday_time_color]
check("3 botões de cor do C com nome claro",
      [b.text() for b in btns] == ["Cor do dia da semana",
                                   "Cor da data",
                                   "Cor do relógio"],
      str([b.text() for b in btns]))
ys = [b.mapTo(win, b.rect().topLeft()).y() for b in btns]
check("botões de cor do C na mesma linha (topo da seção)",
      max(ys) - min(ys) <= 2 and all(b.height() >= 35 for b in btns),
      f"ys={ys} alturas={[b.height() for b in btns]}")
win._set_weekday_part_color("day", "#FF0000")
win._set_weekday_part_color("date", "#00FF00")
win._set_weekday_part_color("time", "#0000FF")
check("cores individuais dia/data/relógio aplicam",
      win.weekday_color == "#ff0000"
      and win.weekday_date_color == "#00ff00"
      and win.weekday_time_color == "#0000ff")

# ---------- câmera/vídeo captura pelo motor ----------
win._cap_engine_ensure()
pump(200)
img = QImage(1920, 1080, QImage.Format_RGB32)
img.fill(QColor(200, 30, 30))
frame = QVideoFrame(img)
check("frame sintético válido", frame.isValid())
st.camera_frame = None
win._ingest_video_frame(frame, 0)   # slot 0 = câmera
pump(600)
check("câmera: frame chega pelo motor (slot 0), reduzido",
      st.camera_frame is not None
      and not st.camera_frame.isNull()
      and st.camera_frame.width() <= C.CAP_FRAME_MAX_W,
      f"cam={None if st.camera_frame is None else st.camera_frame.size()}")
st.video_frame = None
win._ingest_video_frame(QVideoFrame(img), 1)
pump(600)
check("vídeo captura: frame pelo motor, reduzido",
      st.video_frame is not None
      and st.video_frame.width() <= C.CAP_FRAME_MAX_W,
      f"vid={None if st.video_frame is None else st.video_frame.size()}")
# conversão por planos direta (box, sem ampliar)
small = C._mosaic_convert_frame_planes(frame, "box", 1280, 720)
check("conversão box reduz sem ampliar/cortar",
      small is None or (small.width() <= 1280
                        and small.height() <= 720),
      f"{None if small is None else small.size()}")

# ---------- sequência/loop com vídeos reais até o fim ----------
tmp = "/tmp/amedia-v172"
os.makedirs(tmp, exist_ok=True)
ffmpeg = shutil.which("ffmpeg")


def gen(name, color, dur=2.5):
    path = os.path.join(tmp, name)
    if not ffmpeg:
        return None
    r = subprocess.run(
        [ffmpeg, "-y", "-f", "lavfi",
         "-i", f"color=c={color}:s=360x640:r=24:d={dur}",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", path],
        capture_output=True)
    return path if r.returncode == 0 and os.path.isfile(path) else None


v1 = gen("seq1.mp4", "red")
v2 = gen("seq2.mp4", "blue")
win.chk_mosaic.setChecked(True)
pump(200)
if v1 and v2:
    win._mosaic_queue_add_paths(0, [v1, v2])
    pump(800)
    pl = win._mosaic_players[0]
    check("sem loop nativo (sempre Once)",
          pl is not None
          and pl.loops() == QMediaPlayer.Loops.Once,
          f"loops={None if pl is None else pl.loops()}")
    check("sequência começa no 1º tocando",
          st.mosaic_queue_index[0] == 0 and st.mosaic_playing[0])
    # espera REAL: 1º termina (2,5 s) -> 2º; 2º termina -> volta
    seen = []
    t0 = time.time()
    while time.time() - t0 < 16:
        pump(200)
        idx = st.mosaic_queue_index[0]
        if not seen or seen[-1] != idx:
            seen.append(idx)
        if seen == [0, 1, 0]:
            break
    check("vídeos reais: sequência avança e entra em loop",
          seen == [0, 1, 0], f"ordem vista={seen} "
          f"path={st.mosaic_paths[0]} playing={st.mosaic_playing[0]}")
    # somente um vídeo em loop: fim real reinicia o mesmo
    win._mosaic_load(1, v1, play=True)
    pump(800)
    pl1 = win._mosaic_players[1]
    check("um só: sem loop nativo também",
          pl1 is not None
          and pl1.loops() == QMediaPlayer.Loops.Once)
    # seek p/ perto do fim e deixa terminar de verdade
    dur = int(pl1.duration() or 0)
    if dur > 1000:
        pl1.setPosition(dur - 400)
        win._mosaic_prev_pos[1] = dur - 400
        pump(2500)
        pos = int(win._mosaic_players[1].position() or 0) \
            if win._mosaic_players[1] else -1
        check("um só em loop: terminou e reiniciou tocando",
              st.mosaic_playing[1]
              and os.path.basename(st.mosaic_paths[1]) == "seq1.mp4"
              and 0 <= pos < dur - 500,
              f"pos={pos} dur={dur} playing={st.mosaic_playing[1]}")
    else:
        print(f"AVISO duração não sondada (dur={dur})")
    # wrap: posição que voltou (backend reiniciou) avança
    win._mosaic_queue_add_paths(0, [])  # noop
    if st.mosaic_queue_modes[0] == "queue_loop":
        idx_before = st.mosaic_queue_index[0]
        pl0 = win._mosaic_players[0]
        dur0 = int(pl0.duration() or 0) if pl0 else 0
        if dur0 >= 800:
            win._mosaic_prev_pos[0] = dur0 - 100
            win._mosaic_on_position(0, 50, pl0)
            pump(600)
            check("wrap de posição avança a sequência",
                  st.mosaic_queue_index[0] != idx_before,
                  f"{idx_before}->{st.mosaic_queue_index[0]}")
else:
    print("AVISO ffmpeg indisponível")

win.resize(1000, 700)
pump(500)
check("sem rolagem horizontal em 1000x700",
      win._controls_scroll.horizontalScrollBar().maximum() == 0)

print()
if fails:
    print(f"{len(fails)} FALHA(S): {fails}")
    sys.exit(1)
print("TODOS OK", flush=True)
os._exit(0)  # teardown headless (players/threads) não é o teste
