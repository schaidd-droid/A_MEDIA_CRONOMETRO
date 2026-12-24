#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes do botão "+ Vídeos" (fila/vídeo sobre) leve — v1.6.2.

Alan testou a v1.6.1 em 24/12/2026: "ao carregar um video pelo
botão + videos, o video fica travando e demora para carregar".

Causas provadas: duração de TODOS os vídeos da fila sondada na
thread da interface (ffprobe síncrono / QEventLoop até 1,2 s por
arquivo) e conversão de frame em resolução cheia na GUI.
Correção: probe assíncrono/escalonado (nunca com vídeo tocando),
motor _CapFrameEngine fora da GUI, 1º frame aguardado de verdade,
"carregando…" imediato, composição econômica com vídeo tocando.

Rodar: QT_QPA_PLATFORM=offscreen python test_vidq.py
(na VM sem libEGL: LD_LIBRARY_PATH com stub local, só para o teste)
"""
import os
import shutil
import subprocess
import sys
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("HOME", "/tmp/amedia-test-home")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtCore import QTimer, Qt  # noqa: E402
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


def wait_for(fn, timeout_ms=8000):
    end = time.time() + timeout_ms / 1000.0
    while time.time() < end:
        app.processEvents()
        QTest.qWait(10)
        if fn():
            return True
    return fn()


def median(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else 0.0


check("versão é 1.6.4", C.APP_VERSION == "1.6.4", C.APP_VERSION)

# vídeos reais gerados (720p, 1080p, pesado 1440p)
tmp = "/tmp/amedia-vidq-test"
os.makedirs(tmp, exist_ok=True)
paths = []
if shutil.which("ffmpeg"):
    for nome, size in (("v720", "1280x720"), ("v1080", "1920x1080"),
                       ("v1440", "2560x1440")):
        p = os.path.join(tmp, nome + ".mp4")
        if not os.path.exists(p):
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
                 "-i", f"testsrc2=size={size}:rate=30:duration=6",
                 "-f", "lavfi", "-i", "sine=frequency=440:duration=6",
                 "-c:v", "libx264", "-pix_fmt", "yuv420p",
                 "-preset", "veryfast", "-c:a", "aac", "-shortest", p],
                check=True)
        paths.append(p)
check("vídeos de teste gerados", len(paths) == 3, str(paths))

win = C.CronometroApp()
win.resize(1440, 900)
win.show()
pump(500)
st = win.capture

# --- adicionar à fila NÃO bloqueia a GUI (antes: ~300 ms+ de probe) ---
st.vid_queue = list(paths)
st.vid_queue_index = 0
t0 = time.perf_counter()
win._vidq_load_index(0, autoplay=False)
dt_load = (time.perf_counter() - t0) * 1000
t0 = time.perf_counter()
win._vidq_refresh_label()
dt_label = (time.perf_counter() - t0) * 1000
check("carregar na fila não bloqueia a GUI",
      dt_load < 50 and dt_label < 50,
      f"load={dt_load:.1f}ms label={dt_label:.1f}ms")
check("feedback imediato 'carregando…' na fila",
      "carregando" in win.lbl_vidq.text(), win.lbl_vidq.text())

# --- 1º frame chega e pausa nele (sem tela preta) ---
t0 = time.time()
ok = wait_for(lambda: st.video_frame2 is not None
              and not win._vid2_loading)
dt_first = (time.time() - t0) * 1000
check("1º frame chega e sai do 'carregando'",
      ok and "carregando" not in win.lbl_vidq.text(),
      f"{dt_first:.0f}ms label={win.lbl_vidq.text()!r}")
check("pausado no 1º frame (sem autoplay)",
      st.vid2_playing is False
      and st.video_frame2 is not None
      and st.video_frame2.width() == 1280)

# --- durações sondadas de forma assíncrona (fila pausada) ---
ok = wait_for(lambda: len(win._vid_dur_cache) >= 3, 12000)
check("durações da fila sondadas sem bloquear (assíncrono)",
      ok and all(v > 5 for v in win._vid_dur_cache.values()),
      str(win._vid_dur_cache))

# --- play: GUI responsiva, frames pelo motor ---
ticks = []
last = [time.perf_counter()]
tm = QTimer()
tm.setInterval(10)
tm.timeout.connect(lambda: (ticks.append(
    (time.perf_counter() - last[0]) * 1000),
    last.__setitem__(0, time.perf_counter())))
tm.start()
win._vidq_play()
pump(3000)
tm.stop()
ticks = sorted(ticks[5:])
p95 = ticks[int(len(ticks) * 0.95)] if ticks else 999
check("GUI responsiva tocando o vídeo da fila",
      median(ticks) < 16 and p95 < 40,
      f"tick mediana={median(ticks):.1f}ms p95={p95:.1f}ms")
eng = win._cap_engine
check("frames convertidos no motor (fora da GUI)",
      eng is not None and eng.stats_frames_in[2] > 30,
      f"frames={eng.stats_frames_in if eng else None} "
      f"conv_mediana={median(eng.stats_convert_ms):.1f}ms"
      if eng else "")

# --- troca de vídeo sem travar (próximo, pesado 1440p) ---
win._vidq_step(1)   # 1080p, tocando
ok = wait_for(lambda: st.vid_queue_index == 1
              and st.video_frame2 is not None
              and eng.source_size[2][0] == 1920)
check("próximo da fila (1080p) carrega e toca", ok,
      f"src={eng.source_size[2]} frame={st.video_frame2.width()}px")
win._vidq_step(1)   # 1440p pesado
ok = wait_for(lambda: st.vid_queue_index == 2
              and eng.source_size[2][0] == 2560
              and st.video_frame2 is not None
              and st.video_frame2.width() <= C.CAP_FRAME_HEAVY_MAX_W
              and win._vid2_heavy_warned)
check("vídeo pesado (1440p) limitado, sem travar", ok,
      f"src={eng.source_size[2]} frame={st.video_frame2.width()}px "
      f"aviso={win._vid2_heavy_warned}")

# --- pause / limpar fila ---
win._vidq_pause()
pump(200)
check("pause da fila", st.vid2_playing is False)
win._vidq_clear()
pump(300)
check("limpar fila sem crash e sem frame velho",
      st.vid_queue == [] and st.video_frame2 is None
      and "Fila vazia" in win.lbl_vidq.text())

# --- mosaico continua intacto (independência) ---
check("mosaico intacto e desligado",
      st.mosaic_on is False and len(st.mosaic_paths) == 2
      and st.mosaic_muteds == [True, True])

win._cap_engine_stop()
win._mosaic_engine_stop()
print()
if fails:
    print(f"{len(fails)} FALHA(S): {fails}")
    sys.exit(1)
print("TODOS OS TESTES DO +VÍDEOS PASSARAM")
