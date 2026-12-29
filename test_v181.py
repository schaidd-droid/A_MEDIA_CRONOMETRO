#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes v1.8.1 (Mac): motor GPU padrão no macOS, VAO (core
profile estrito do Mac), formatos RGB empacotados do
AVFoundation, migração de settings e layout 1440x900.
GL real não existe headless: render prova-se no Mac do Alan.
Rodar: QT_QPA_PLATFORM=offscreen python test_v181.py"""
import os, sys, time, json
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("HOME", "/tmp/amedia-test-home-v181")
os.environ.pop("A_MEDIA_GPU", None)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PySide6.QtCore import QSize
from PySide6.QtMultimedia import QVideoFrame, QVideoFrameFormat
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
app = QApplication([])
import A_Media_Cronometro as C
fails = []
def check(name, cond, extra=""):
    print(("OK  " if cond else "FALHA ") + name +
          (f"  {extra}" if extra else ""), flush=True)
    if not cond:
        fails.append(name)
def pump(ms=300):
    end = time.time() + ms / 1000
    while time.time() < end:
        app.processEvents(); QTest.qWait(5)
def make_frame(w, h, fmt, value=128):
    PF = QVideoFrameFormat.PixelFormat
    f = QVideoFrame(QVideoFrameFormat(QSize(w, h), getattr(PF, fmt)))
    f.map(QVideoFrame.MapMode.WriteOnly)
    for pl in range(f.planeCount()):
        mv = memoryview(f.bits(pl))
        mv[:] = bytes([value]) * len(mv)
    f.unmap()
    return f

check("versão é 1.8.1", C.APP_VERSION == "1.8.1", C.APP_VERSION)

# padrão GPU por plataforma (simulado)
_real = sys.platform
for plat, esperado in [("win32", True), ("darwin", True),
                       ("linux", False)]:
    sys.platform = plat
    try:
        check(f"padrão GPU {plat}={esperado}",
              C._gpu_default_enabled() is esperado)
    finally:
        sys.platform = _real
os.environ["A_MEDIA_GPU"] = "0"
sys.platform = "darwin"
try:
    check("env A_MEDIA_GPU=0 força CPU no Mac",
          C._gpu_default_enabled() is False)
finally:
    sys.platform = _real
    os.environ.pop("A_MEDIA_GPU", None)

# formatos RGB empacotados (AVFoundation): modo 0 + swap_rb
for fmt, swap in [("Format_BGRA8888", True),
                  ("Format_ARGB8888", True),
                  ("Format_BGRX8888", True),
                  ("Format_XRGB8888", True),
                  ("Format_RGBA8888", False),
                  ("Format_RGBX8888", False),
                  ("Format_ABGR8888", False),
                  ("Format_XBGR8888", False)]:
    d = C._gpu_frame_descriptor(make_frame(640, 480, fmt))
    check(f"descritor {fmt} modo0 swap_rb={swap}",
          d is not None and d["mode"] == 0
          and d["swap_rb"] is swap
          and len(d["planes"]) == 1
          and d["planes"][0]["comp"] == 4,
          str(d and (d["mode"], d["swap_rb"])))
# YUV continua sem swap_rb
d = C._gpu_frame_descriptor(make_frame(640, 480, "Format_NV12"))
check("NV12 swap_rb=False", d is not None and d["swap_rb"] is False)

# shader/VAO presentes no código (GL real só no Mac)
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                        "A_Media_Cronometro.py"),
           encoding="utf-8").read()
check("shader tem u_swap_rb", "u_swap_rb" in C._GPU_FRAGMENT)
check("VAO criado e ligado",
      "QOpenGLVertexArrayObject" in src and "self._vao.bind()" in src)
check("core profile 3.3 (macOS)",
      "setVersion(3, 3)" in src and "CoreProfile" in src)
check("Mac nunca showFullScreen na saída",
      'fullscreen and sys.platform != "darwin"' in src)

# janela + layout MacBook Air 1440x900
win = C.CronometroApp(); win.resize(1440, 900); win.show(); pump(600)
check("título mostra v1.8.1", "v1.8.1" in win.windowTitle(),
      win.windowTitle())
check("sem rolagem horizontal 1440x900",
      win._controls_scroll.horizontalScrollBar().maximum() == 0)
check("caixa Motor GPU existe e habilitada",
      win.chk_gpu_b is not None and win.chk_gpu_b.isEnabled())

# migração settings: Mac <1.8.1 com false -> GPU liga;
# Mac >=1.8.1 com false -> respeita; Windows false -> respeita
path = win._settings_path()
for plat, ver, salvo, esperado in [
        ("darwin", "1.8.0", False, True),
        ("darwin", "1.7.4", False, True),
        ("darwin", "1.8.1", False, False),
        ("darwin", "1.8.0", True, True),
        ("win32", "1.8.0", False, False)]:
    path.write_text(json.dumps(
        {"version": ver, "maximized": True,
         "gpu_monitor_b": salvo}), encoding="utf-8")
    win._gpu_user_enabled = not esperado
    sys.platform = plat
    try:
        win._load_settings()
    finally:
        sys.platform = _real
    check(f"settings {plat} v{ver} gpu={salvo} -> {esperado}",
          win._gpu_user_enabled is esperado,
          str(win._gpu_user_enabled))

print("\n" + ("TODOS OK" if not fails else f"FALHAS: {fails}"))
sys.stdout.flush()
os._exit(1 if fails else 0)
