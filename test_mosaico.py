#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes do mosaico de 3 vídeos no Monitor B + barrinha roxa (v1.5.0)
e da otimização v1.5.1 (leve, sem travar; áudio nasce mutado).

Pedido do Alan (24/12/2026): adicionar 3 vídeos ao mesmo tempo no
input da tela B, em mosaico vertical lado a lado, como ferramenta
ADICIONAL e INDEPENDENTE (manter todos os efeitos/controles
existentes); e subir a barrinha roxa ao topo dos controles.

Rodar: QT_QPA_PLATFORM=offscreen python test_mosaico.py
"""
import os
import shutil
import subprocess
import sys
import time

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("HOME", "/tmp/amedia-test-home")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from PySide6.QtCore import QPoint, Qt  # noqa: E402
from PySide6.QtGui import QColor, QImage  # noqa: E402
from PySide6.QtTest import QTest  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

app = QApplication([])

import A_Media_Cronometro as C  # noqa: E402

fails = []


def check(name, cond, extra=""):
    print(("OK  " if cond else "FALHA ") + name + (f"  {extra}" if extra else ""),
          flush=True)
    if not cond:
        fails.append(name)


def pump(ms=300):
    end = time.time() + ms / 1000.0
    while time.time() < end:
        app.processEvents()
        QTest.qWait(10)


def composite(win):
    win._cap_composite_t = 0.0
    return win._get_capture_composite_frame()


check("versão é 1.5.1", C.APP_VERSION == "1.5.1", C.APP_VERSION)

win = C.CronometroApp()
win.resize(1440, 900)
win.show()
pump(400)
host = win._controls_host

# --- barrinha roxa (ROTEAMENTO) no topo dos controles ---
# Antes da v1.5.0 ela ficava a ~604 px do topo da coluna (medido).
ry = win._routing_header.mapTo(host, QPoint(0, 0)).y()
logo_y = win.lbl_logo.mapTo(host, QPoint(0, 0)).y()
check("barrinha roxa subiu ao topo (logo abaixo do logo)",
      0 < ry < 220, f"y={ry}px (antes ~604px)")
check("barrinha roxa abaixo do logo, sem sobrepor",
      ry >= logo_y + win.lbl_logo.height(),
      f"logo_y={logo_y} logo_h={win.lbl_logo.height()} roxa_y={ry}")
check("sem rolagem horizontal dos controles em 1440x900",
      win._controls_scroll.horizontalScrollBar().maximum() == 0,
      f"max={win._controls_scroll.horizontalScrollBar().maximum()}")

# --- mosaico começa desligado e independente ---
st = win.capture
check("mosaico começa desligado", st.mosaic_on is False)
check("controles do mosaico existem",
      hasattr(win, "chk_mosaic") and len(win._mosaic_lbls) == 3)
check("áudio do mosaico nasce MUTADO",
      st.mosaic_muted is True and win.btn_mosaic_mute.isChecked()
      and win.btn_mosaic_mute.text() == "🔇")
my = win._mosaic_header.mapTo(host, QPoint(0, 0)).y()
by = win._section_b_header.mapTo(host, QPoint(0, 0)).y()
check("mosaico junto aos controles da captura (seção B)",
      by < my < by + 120, f"secaoB_y={by} mosaico_y={my}")

# estado prévio da captura que NÃO pode ser apagado pelo mosaico
st.bg_color = QColor(20, 30, 90)
st.bg_kind = "color"
st.cam_shape = "circle"
st.media_scale = 0.42
antes = (st.bg_kind, st.cam_shape, st.media_scale,
         st.bg_color.name(), st.show_camera, st.overlay_crono)

# --- composição com frames sintéticos (mesmo caminho de desenho) ---
for i, col in enumerate((QColor(255, 0, 0), QColor(0, 255, 0),
                         QColor(0, 0, 255))):
    img = QImage(1280, 720, QImage.Format_RGB32)
    img.fill(col)
    st.mosaic_frames[i] = img
win.chk_mosaic.setChecked(True)
pump(200)
img = composite(win)
check("mosaico ligado", st.mosaic_on is True)
check("faixa 1 (esquerda) vermelha",
      img.pixelColor(320, 200).red() > 200
      and img.pixelColor(320, 200).green() < 80,
      img.pixelColor(320, 200).name())
check("faixa 2 (meio) verde",
      img.pixelColor(960, 200).green() > 200
      and img.pixelColor(960, 200).red() < 80,
      img.pixelColor(960, 200).name())
check("faixa 3 (direita) azul",
      img.pixelColor(1600, 200).blue() > 200
      and img.pixelColor(1600, 200).red() < 80,
      img.pixelColor(1600, 200).name())

# encaixe "ajustar inteiro": vídeo 16:9 inteiro na faixa vertical
win.combo_mosaic_fit.setCurrentIndex(
    win.combo_mosaic_fit.findData("fit"))
pump(100)
img = composite(win)
check("fit: centro da faixa tem o vídeo",
      img.pixelColor(320, 540).red() > 200, img.pixelColor(320, 540).name())
check("fit: topo da faixa fica escuro (sem distorcer)",
      img.pixelColor(320, 60).red() < 80, img.pixelColor(320, 60).name())
win.combo_mosaic_fit.setCurrentIndex(
    win.combo_mosaic_fit.findData("crop"))
pump(100)

# --- vídeos reais (ffmpeg local) nas 3 faixas ---
tmp = "/tmp/amedia-mosaic-test"
os.makedirs(tmp, exist_ok=True)
paths = []
if shutil.which("ffmpeg"):
    for cor in ("red", "green", "blue"):
        pth = os.path.join(tmp, cor + ".mp4")
        subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi",
             "-i", f"color=c={cor}:s=640x360:r=30:d=3",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", pth],
            check=False, timeout=60)
        if os.path.isfile(pth):
            paths.append(pth)
if len(paths) == 3:
    for i, pth in enumerate(paths):
        st.mosaic_frames[i] = None
        check(f"carrega vídeo real na faixa {i + 1}",
              win._mosaic_load(i, pth, play=True) is True)
    end = time.time() + 8
    while time.time() < end and not all(
            f is not None for f in st.mosaic_frames):
        pump(100)
    check("3 vídeos reais decodificando (frames nas 3 faixas)",
          all(f is not None and not f.isNull() for f in st.mosaic_frames),
          str([None if f is None else (f.width(), f.height())
               for f in st.mosaic_frames]))
    check("sem erro nas faixas", st.mosaic_errors == ["", "", ""],
          str(st.mosaic_errors))
    img = composite(win)
    check("mosaico real: esquerda vermelha / direita azul",
          img.pixelColor(320, 200).red() > 150
          and img.pixelColor(1600, 200).blue() > 150,
          f"{img.pixelColor(320, 200).name()} / "
          f"{img.pixelColor(1600, 200).name()}")
    check("vídeos inseridos nascem mutados (áudios reais)",
          st.mosaic_muted is True and all(
              a is None or a.isMuted() for a in win._mosaic_audios))
    check("carga do mosaico é contada (freia a composição)",
          win._capture_media_load() >= 3.0,
          f"load={win._capture_media_load():.1f}")
    # tempo de composição com o mosaico ligado (medição, não trava)
    _ts = []
    for _ in range(20):
        win._cap_composite_t = 0.0
        _t0 = time.perf_counter()
        win._get_capture_composite_frame()
        _ts.append((time.perf_counter() - _t0) * 1000)
    _ts.sort()
    print(f"INFO composite mosaico ms: med={_ts[len(_ts)//2]:.1f} "
          f"max={_ts[-1]:.1f}", flush=True)
    check("composição do mosaico rápida (<25ms mediano aqui)",
          _ts[len(_ts) // 2] < 25, f"med={_ts[len(_ts)//2]:.1f}ms")
    # inserir vídeo novo REMUTA mesmo se o Alan tinha desmutado,
    # e a chamada de inserir não bloqueia a interface
    win.btn_mosaic_mute.setChecked(False)
    pump(80)
    check("desmutar manualmente funciona", st.mosaic_muted is False)
    _t0 = time.perf_counter()
    win._mosaic_load(0, paths[0], play=True)
    _dt_ms = (time.perf_counter() - _t0) * 1000
    check("inserir vídeo não bloqueia a interface (<50ms)",
          _dt_ms < 50, f"{_dt_ms:.1f}ms")
    check("inserir vídeo novo volta a mutar",
          st.mosaic_muted is True and win.btn_mosaic_mute.isChecked())
    # subir o volume manualmente desmuta
    win.slider_mosaic_vol.setValue(55)
    pump(80)
    check("subir o volume desmuta (som manual do Alan)",
          st.mosaic_muted is False and st.mosaic_volume == 55)
    win._mosaic_force_muted()
    # vídeo grande (1920x1080): frame guardado limitado a 640x720
    _big = os.path.join(tmp, "big.mp4")
    subprocess.run(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi",
         "-i", "color=c=yellow:s=1920x1080:r=30:d=3",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", _big],
        check=False, timeout=60)
    if os.path.isfile(_big):
        st.mosaic_frames[0] = None
        win._mosaic_load(0, _big, play=True)
        _end = time.time() + 8
        while time.time() < _end and st.mosaic_frames[0] is None:
            pump(100)
        _f = st.mosaic_frames[0]
        check("frame de vídeo 1080p limitado a 640x720",
              _f is not None and _f.width() <= 640 and _f.height() <= 720,
              str(None if _f is None else (_f.width(), _f.height())))
    # pause/play de todos e por faixa
    win.btn_mosaic_pause_all.click()
    pump(150)
    check("pause de todos", st.mosaic_playing == [False, False, False])
    win._mosaic_toggle(1)
    pump(150)
    check("play só da faixa 2",
          st.mosaic_playing == [False, True, False], str(st.mosaic_playing))
    # volume/mudo próprios
    win.slider_mosaic_vol.setValue(30)
    win.btn_mosaic_mute.setChecked(True)
    pump(100)
    check("volume/mudo do mosaico independentes",
          st.mosaic_volume == 30 and st.mosaic_muted is True)
    win.btn_mosaic_mute.setChecked(False)
else:
    print("AVISO ffmpeg indisponível — vídeos reais não testados aqui")

# arquivo inválido: aviso na faixa, sem derrubar o resto
win._mosaic_load(0, "/tmp/nao-existe-mosaico.mp4", play=True)
pump(150)
check("arquivo inválido gera aviso na faixa",
      bool(st.mosaic_errors[0]), st.mosaic_errors[0])
win._mosaic_clear(0)
pump(100)
check("remover vídeo limpa a faixa",
      st.mosaic_paths[0] is None and st.mosaic_frames[0] is None)

# --- FECHAR SAÍDAS com o mosaico ligado ---
win.btn_studio_open_outputs.click()
pump(300)
check("ABRIR SAÍDAS abre captura com mosaico",
      any(w.isVisible() for w in win.capture_outputs.values()))
win.btn_studio_close_outputs.click()
pump(300)
check("FECHAR SAÍDAS fecha tudo com mosaico ligado",
      win.capture_outputs == {} and win.outputs == {}
      and win.weekday_outputs == {})
check("painel visível após FECHAR", win.isVisible())

# --- desligar volta ao comportamento atual, sem apagar configurações ---
win.chk_mosaic.setChecked(False)
pump(200)
check("mosaico desligado", st.mosaic_on is False)
check("mosaico pausado ao desligar",
      st.mosaic_playing == [False, False, False])
depois = (st.bg_kind, st.cam_shape, st.media_scale,
          st.bg_color.name(), st.show_camera, st.overlay_crono)
check("configurações da captura intactas (independência)",
      antes == depois, f"{antes} -> {depois}")
img = composite(win)
check("desligado: cena volta ao fundo anterior (sem faixas)",
      img.pixelColor(320, 200).name() == img.pixelColor(1600, 200).name(),
      f"{img.pixelColor(320, 200).name()} / "
      f"{img.pixelColor(1600, 200).name()}")

# janela menor sem corte horizontal
win.resize(1000, 700)
pump(400)
check("sem rolagem horizontal dos controles em 1000x700",
      win._controls_scroll.horizontalScrollBar().maximum() == 0,
      f"max={win._controls_scroll.horizontalScrollBar().maximum()}")

print(flush=True)
if fails:
    print(f"{len(fails)} FALHA(S): {fails}", flush=True)
    os._exit(1)
print("TODOS OK", flush=True)
os._exit(0)
