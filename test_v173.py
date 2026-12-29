#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes v1.8.0 (Windows): revisão profunda da reprodução do
Monitor B — motores acordam no frame (sem esperar timer de
33 ms), aceite por agenda alinhado a 30 fps, conversão por
planos com stride direto, composto vivo 1280x720 com cache por
assinatura, câmera negociada ≤1080p30 e diagnóstico de fps.

Rodar: QT_QPA_PLATFORM=offscreen python test_v173.py
"""
import os
import statistics
import sys
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("HOME", "/tmp/amedia-test-home")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtCore import QSize  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtMultimedia import QVideoFrame, QVideoFrameFormat  # noqa: E402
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
        QTest.qWait(5)


def make_frame(w, h, fmt_name="Format_NV12"):
    PF = QVideoFrameFormat.PixelFormat
    fmt = QVideoFrameFormat(QSize(w, h), getattr(PF, fmt_name))
    f = QVideoFrame(fmt)
    f.map(QVideoFrame.MapMode.WriteOnly)
    for pl in range(f.planeCount()):
        mv = memoryview(f.bits(pl))
        mv[:] = bytes([90 + pl * 50]) * len(mv)
    f.unmap()
    return f


check("versão é 1.8.0", C.APP_VERSION == "1.8.0", C.APP_VERSION)

# ---------- cadência: 30 fps com jitter não descarta o regular ----------
due = (1.0, 0.0)
accepted = 0
t = 1000.0
for k in range(90):  # 3 s a 30 fps, jitter de chegada ±4 ms
    jitter = (0.004 if k % 3 == 0 else -0.003 if k % 3 == 1 else 0.0)
    ok, due = C._cadence_accept(t + k / 30.0 + jitter, due, 0.031)
    accepted += 1 if ok else 0
check("cadência aceita 30 fps com jitter (sem engasgo ritmado)",
      accepted >= 88, f"aceitos={accepted}/90")
# 60 fps numa faixa de 30: metade entra, sem derivar
due = (1.0, 0.0)
accepted = 0
for k in range(120):
    ok, due = C._cadence_accept(t + k / 60.0, due, 0.031)
    accepted += 1 if ok else 0
check("cadência limita 60->30 fps", 55 <= accepted <= 68,
      f"aceitos={accepted}/120")

# ---------- tetos alinhados à fonte ----------
check("1080p/1080x1920 a 30 fps", C._mosaic_frame_limits(1920, 1080)[0] <= 0.031
      and C._mosaic_frame_limits(1080, 1920)[0] <= 0.031)
check("1440p a 25 fps pesado", C._mosaic_frame_limits(2560, 1440) == (0.040, True))
check("4K a 20 fps pesado", C._mosaic_frame_limits(3840, 2160) == (0.050, True))
check("captura teto 1280", C.CAP_FRAME_MAX_W == 1280)

# ---------- câmera: formato negociado ----------
s1080 = C._camera_format_score(1920, 1080, 30, "Format_NV12")
check("câmera prefere 1080p30 NV12 a 4K60",
      s1080 > C._camera_format_score(3840, 2160, 60, "Format_NV12"))
check("câmera prefere 1080p30 a 1080p60 MJPEG",
      s1080 > C._camera_format_score(1920, 1080, 60, "Format_MJPEG"))
check("câmera prefere 1080p30 a 720p30",
      s1080 > C._camera_format_score(1280, 720, 30, "Format_NV12"))

# ---------- motor do mosaico acorda no frame (sem timer) ----------
eng = C._MosaicEngine()
got = []
eng.frame_ready.connect(lambda c, t_, g: got.append(c))
eng.set_enabled(True)
pump(50)
got.clear()
t0 = time.time()
check("submit aceito", eng.submit_frame(0, make_frame(1080, 1920)))
pump(200)
check("motor converte sem esperar timer de 33 ms",
      len(got) >= 1 and got[-1].width() == C.MOSAIC_CANVAS_W,
      f"canvas={len(got)} em {(time.time()-t0)*1000:.0f}ms")
check("stats de saída p/ diagnóstico", len(eng.stats_out_t) >= 1)

# ---------- motor da captura acorda + teto 1280 ----------
cap = C._CapFrameEngine()
imgs = []
cap.frame_ready.connect(lambda slot, img, gen, sw, sh: imgs.append(img))
cap.submit_frame(0, make_frame(1920, 1080))
pump(300)
check("captura converte sem timer e ≤1280x720",
      bool(imgs) and imgs[-1].width() <= 1280
      and imgs[-1].height() <= 720,
      f"{imgs[-1].size() if imgs else None}")

# ---------- timing de conversão (matriz) ----------
for (w, h, fmt, fit, dw, dh) in [
        (1080, 1920, "Format_NV12", "crop", 426, 720),
        (1920, 1080, "Format_NV12", "crop", 426, 720),
        (3840, 2160, "Format_NV12", "crop", 426, 720),
        (2160, 3840, "Format_YUV420P10", "crop", 426, 720),
        (1920, 1080, "Format_NV12", "box", 1280, 720)]:
    f = make_frame(w, h, fmt)
    ts = []
    for _ in range(20):
        a = time.perf_counter()
        img = C._mosaic_convert_frame_planes(f, fit, dw, dh)
        ts.append((time.perf_counter() - a) * 1000)
    med = statistics.median(ts)
    check(f"conversão {w}x{h} {fmt} {fit} mediana < 8 ms",
          img is not None and not img.isNull() and med < 8,
          f"med={med:.2f}ms")

# ---------- janela: composto vivo + assinatura + diagnóstico ----------
win = C.CronometroApp()
win.resize(1440, 900)
win.show()
pump(600)
check("sem rolagem horizontal em 1440x900",
      win._controls_scroll.horizontalScrollBar().maximum() == 0)
check("diagnóstico do Monitor B existe",
      getattr(win, "lbl_perf_b", None) is not None)
st = win.capture
img = QImage(1280, 720, QImage.Format_RGB32)
img.fill(QColor(40, 80, 120))
st.camera_frame = img
st.camera_on = True
st.show_camera = True
win._cap_composite_t = 0.0
comp = win._get_capture_composite_frame()
check("composto vivo é 1280x720", comp is not None
      and (comp.width(), comp.height()) == (1280, 720),
      f"{comp.size() if comp else None}")
comp2 = win._get_capture_composite_frame()
check("composto sem mudança vem do cache (mesmo buffer)",
      comp2 is comp)
st.camera_on = False
st.camera_frame = None
win._cap_composite_t = 0.0
comp3 = win._get_capture_composite_frame()
check("composto estático segue 1920x1080",
      comp3 is not None and (comp3.width(), comp3.height()) == (1920, 1080),
      f"{comp3.size() if comp3 else None}")
win._perf_diag_tick()
check("diagnóstico atualiza sem erro",
      win.lbl_perf_b.text().startswith("Monitor B:"))

print()
if fails:
    print("FALHAS:", fails)
    sys.exit(1)
print("TODOS OK", flush=True)
os._exit(0)
