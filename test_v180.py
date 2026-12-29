#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes v1.8.0: motor GPU Monitor B — descritores de frame,
UV (crop/fit/rotação/espelho), matriz de cor, hub, cena em
camadas, fallback automático e diagnóstico.
GL real não existe headless: render prova-se no notebook.
Rodar: QT_QPA_PLATFORM=offscreen python test_v180.py"""
import os, sys, time
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("HOME", "/tmp/amedia-test-home")
os.environ.pop("A_MEDIA_GPU", None)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PySide6.QtCore import QSize
from PySide6.QtGui import QColor, QImage, QPixmap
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
def make_frame(w, h, fmt="Format_NV12", value=128, rotation=None):
    PF = QVideoFrameFormat.PixelFormat
    vf = QVideoFrameFormat(QSize(w, h), getattr(PF, fmt))
    if rotation is not None:
        vf.setRotation(rotation)
    f = QVideoFrame(vf)
    f.map(QVideoFrame.MapMode.WriteOnly)
    for pl in range(f.planeCount()):
        mv = memoryview(f.bits(pl))
        mv[:] = bytes([value]) * len(mv)
    f.unmap()
    return f

check("versão é 1.8.1", C.APP_VERSION == "1.8.1", C.APP_VERSION)
check("GPU importável", C.GPU_WIDGET_OK is True)
check("padrão GPU Windows+Mac (v1.8.1)",
      C._gpu_default_enabled()
      == (sys.platform in ("win32", "darwin")))
os.environ["A_MEDIA_GPU"] = "0"
check("env força CPU", C._gpu_default_enabled() is False)
os.environ["A_MEDIA_GPU"] = "1"
check("env força GPU", C._gpu_default_enabled() is True)
os.environ.pop("A_MEDIA_GPU", None)

# descritores por formato
for fmt, mode, planes in [
        ("Format_NV12", 1, 2), ("Format_NV21", 1, 2),
        ("Format_YUV420P", 2, 3), ("Format_YV12", 2, 3),
        ("Format_YUV422P", 2, 3), ("Format_P010", 1, 2),
        ("Format_YUV420P10", 2, 3), ("Format_YUYV", 3, 1),
        ("Format_UYVY", 4, 1), ("Format_Y8", 5, 1)]:
    d = C._gpu_frame_descriptor(make_frame(640, 480, fmt))
    check(f"descritor {fmt}", d is not None and d["mode"] == mode
          and len(d["planes"]) == planes, str(d and d["mode"]))
d = C._gpu_frame_descriptor(make_frame(640, 480, "Format_NV21"))
check("NV21 troca UV", d["swap_uv"] is True)
d = C._gpu_frame_descriptor(make_frame(640, 480, "Format_YUV420P10"))
check("420P10 escala 10-bit", d["yuv_scale"] == 64.0)
d = C._gpu_frame_descriptor(make_frame(640, 480, "Format_RGBA8888"))
check("RGBA direto p/ textura (v1.8.1 Mac)",
      d is not None and d["mode"] == 0 and d["swap_rb"] is False)
d = C._gpu_frame_descriptor(make_frame(1920, 1080, "Format_NV12"))
check("plano Y 1920x1080", d["planes"][0]["w"] == 1920
      and d["planes"][0]["h"] == 1080)
check("plano UV 960x540", d["planes"][1]["w"] == 960
      and d["planes"][1]["h"] == 540)

# matriz de cor: cinza limitado (Y=128,U=V=128) -> ~0.5 neutro
rows, off = C._gpu_yuv_rows("BT709", "Limited", 1920, 1080)
yuv = (128 / 255, 128 / 255, 128 / 255)
rgb = [sum(r[i] * (yuv[i] - off[i]) for i in range(3))
       for r in rows]
check("709 limitado cinza neutro",
      all(abs(v - 0.502) < 0.02 for v in rgb), str(rgb))
rows_f, off_f = C._gpu_yuv_rows("BT601", "Full", 640, 480)
check("601 full offset Y=0", off_f[0] == 0.0)

# UV: crop vertical em faixa, fit inteiro, rotação, espelho
desc = C._gpu_frame_descriptor(make_frame(1080, 1920, "Format_NV12"))
o, vx, vy = C._gpu_uv_vectors(desc, 640, 1080, fit="crop")
check("crop faixa: UV y parcial centrado",
      o[0] == 0.0 and 0.02 < o[1] < 0.03 and vx == (1.0, 0.0)
      and 0.94 < vy[1] < 0.96, f"{o} {vx} {vy}")
o, vx, vy = C._gpu_uv_vectors(desc, 640, 1080, fit="fit")
check("fit: UV inteiro", o == (0.0, 0.0) and vx == (1.0, 0.0)
      and vy == (0.0, 1.0))
rot = getattr(QVideoFrameFormat, "Rotation", None)
try:
    from PySide6.QtMultimedia import QtVideo
    r90 = QtVideo.Rotation.Clockwise90
except Exception:
    r90 = None
if r90 is not None:
    d90 = C._gpu_frame_descriptor(
        make_frame(1920, 1080, "Format_NV12", rotation=r90))
    check("rotação 90: exibido vertical",
          (d90["disp_w"], d90["disp_h"], d90["rot"]) == (1080, 1920, 90),
          str((d90["disp_w"], d90["disp_h"], d90["rot"])))
    o, vx, vy = C._gpu_uv_vectors(d90, 640, 1080, fit="fit")
    check("rotação 90: UV gira", abs(vx[0]) < 0.01 and vx[1] < -0.9
          and vy[0] > 0.9 and abs(vy[1]) < 0.01, f"{o} {vx} {vy}")

# hub mailbox + luminância
hub = C._GpuFrameHub()
hub.submit("mosaic0", make_frame(320, 240, "Format_NV12", 200), gen=1)
hub.submit("mosaic0", make_frame(320, 240, "Format_NV12", 210), gen=1)
cur = hub.get("mosaic0")
check("hub guarda último frame", cur["seq"] == 2)
check("hub luminância clara", (cur["lum"] or 0) > 150,
      str(cur["lum"]))
check("hub expected luminance",
      (hub.expected_luminance(("mosaic0",)) or 0) > 150)
hub.clear("mosaic0")
check("hub clear", hub.get("mosaic0") is None)

# janela: cena em camadas + fallback + diagnóstico
win = C.CronometroApp(); win.resize(1440, 900); win.show(); pump(600)
check("sem rolagem horizontal 1440x900",
      win._controls_scroll.horizontalScrollBar().maximum() == 0)
check("checkbox motor GPU existe",
      getattr(win, "chk_gpu_b", None) is not None)
check("superfície GPU no PVW",
      getattr(win.preview_capture, "_gpu_widget", None) is not None)
win._gpu_set_enabled(True, save=False)
check("GPU ativa ao ligar", win._gpu_is_active() is True)
check("superfície GPU visível",
      win.preview_capture._gpu_widget.isVisible() is True)

st = win.capture
st.mosaic_on = True
st.mosaic_order = [0, 1, 2]; st.mosaic_visible = [True, True, True]
st.mosaic_paths = ["a.mp4", "b.mp4"]; st.mosaic_fit = "crop"
tile = QImage(426, 720, QImage.Format_RGB32)
tile.fill(QColor(16, 24, 48)); st.mosaic_panel_tile = tile
win._gpu_submit("mosaic0", make_frame(1080, 1920, "Format_NV12"),
                gen=7)
win._gpu_submit("mosaic1", make_frame(720, 1280, "Format_YUV420P"),
                gen=7)
pump(200)
layers = win._gpu_scene_layers()
vids = [l for l in layers if l["kind"] == "video"]
check("cena mosaico: 2 vídeos GPU", len(vids) == 2, str(len(vids)))
check("faixas iguais 640px",
      [l["rect"][2] for l in vids] == [640, 640],
      str([l["rect"] for l in vids]))
check("1º frame gera tile placeholder",
      st.mosaic_frames[0] is not None)
# desligar vertical + trocar ordem
st.mosaic_visible = [True, False, True]
st.mosaic_order = [2, 0, 1]
layers = win._gpu_scene_layers()
vids = [l for l in layers if l["kind"] == "video"]
check("vertical desligada some", len(vids) == 1)
check("2 espaços = 960px", vids[0]["rect"] == (960, 0, 960, 1080),
      str(vids[0]["rect"]))
st.mosaic_visible = [True, True, True]; st.mosaic_order = [0, 1, 2]

# captura: câmera + fundo vídeo + vídeo sobre + overlay
st.mosaic_on = False
st.bg_kind = "video"; st.bg_playing = True
st.camera_on = True; st.show_camera = True
st.cam_shape = "circle"; st.media_scale = 0.42
st.media_pos = (0.82, 0.74)
st.vid2_shape = "vertical"; st.show_image2 = True
st.overlay_crono = True; st.overlay_clock = True
win._gpu_submit("cap0", make_frame(1280, 720, "Format_NV12"), gen=3)
win._gpu_submit("cap1", make_frame(1920, 1080, "Format_NV12"), gen=3)
win._gpu_submit("cap2", make_frame(720, 1280, "Format_YUYV"), gen=3)
pump(200)
layers = win._gpu_scene_layers()
kinds = [l["kind"] for l in layers]
check("cena captura: cor+fundo+sobre+câmera+overlay",
      kinds[0] == "color" and kinds.count("video") == 3
      and kinds[-1] == "image", str(kinds))
cam = [l for l in layers if l["kind"] == "video"
       and l.get("shape") == "circle"]
check("câmera círculo na cena", len(cam) == 1)
check("1º frame câmera liga estado", st.camera_on is True)

# diagnóstico mostra motor
win._perf_diag_tick()
check("diagnóstico motor GPU",
      "motor GPU" in win.lbl_perf_b.text(), win.lbl_perf_b.text())

# fallback automático: esconde GPU, CPU assume, diagnóstico avisa
win._gpu_fallback("teste de falha")
check("fallback desativa GPU", win._gpu_is_active() is False)
check("fallback esconde superfície",
      win.preview_capture._gpu_widget.isVisible() is False)
win._perf_diag_tick()
check("diagnóstico reserva CPU",
      "motor CPU (reserva" in win.lbl_perf_b.text(),
      win.lbl_perf_b.text())
# religar limpa a falha
win._gpu_set_enabled(True, save=False)
check("religar limpa falha", win._gpu_is_active() is True)
win._gpu_set_enabled(False, save=False)
check("desligar volta CPU", win._gpu_is_active() is False)
win._perf_diag_tick()
check("diagnóstico motor CPU",
      win.lbl_perf_b.text().startswith("Monitor B: motor CPU"),
      win.lbl_perf_b.text())

print()
if fails:
    print("FALHAS:", fails); sys.exit(1)
print("TODOS OK")
os._exit(0)
