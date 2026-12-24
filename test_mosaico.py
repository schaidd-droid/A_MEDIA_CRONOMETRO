#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes do mosaico de 2 vídeos com MOTOR dedicado (v1.6.0).

Alan testou a v1.5.1 no Windows (24/12/2026): "ainda esta travando e
pesado". Pedido: mosaico para SOMENTE DOIS vídeos e um motor para
esse input que rode liso e não trave. Áudio nasce mutado (v1.5.1).

Rodar: QT_QPA_PLATFORM=offscreen python test_mosaico.py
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

from PySide6.QtCore import QPoint, Qt, QTimer  # noqa: E402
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


def median(xs):
    xs = sorted(xs)
    return xs[len(xs) // 2] if xs else 0.0


check("versão é 1.6.0", C.APP_VERSION == "1.6.0", C.APP_VERSION)
check("mosaico é de 2 faixas", C.MOSAIC_LANES == 2
      and C.MOSAIC_CANVAS_W == 1280 and C.MOSAIC_LANE_W == 640)

win = C.CronometroApp()
win.resize(1440, 900)
win.show()
pump(400)
host = win._controls_host
st = win.capture

# --- barrinha roxa (ROTEAMENTO) no topo dos controles (v1.5.0) ---
ry = win._routing_header.mapTo(host, QPoint(0, 0)).y()
logo_y = win.lbl_logo.mapTo(host, QPoint(0, 0)).y()
check("barrinha roxa no topo (logo abaixo do logo)",
      0 < ry < 220 and ry >= logo_y + win.lbl_logo.height(),
      f"y={ry}px")
check("sem rolagem horizontal dos controles em 1440x900",
      win._controls_scroll.horizontalScrollBar().maximum() == 0)

# --- 2 faixas, desligado, mutado ---
check("mosaico começa desligado", st.mosaic_on is False)
check("controles de 2 vídeos (sem 3ª faixa)",
      len(win._mosaic_lbls) == 2 and len(st.mosaic_paths) == 2
      and "2 vídeos" in win._mosaic_header.text())
check("áudio do mosaico nasce MUTADO",
      st.mosaic_muted is True and win.btn_mosaic_mute.isChecked()
      and win.btn_mosaic_mute.text() == "🔇")

# --- migração segura: estado antigo com 3 vídeos ---
st.mosaic_paths = ["/tmp/a.mp4", "/tmp/b.mp4", "/tmp/c.mp4"]
st.mosaic_frames = [None, None, None]
st.mosaic_errors = ["", "", ""]
st.mosaic_playing = [True, False, True]
win._mosaic_normalize_state()
check("migração 3->2 mantém os 2 primeiros, sem crash",
      st.mosaic_paths == ["/tmp/a.mp4", "/tmp/b.mp4"]
      and len(st.mosaic_frames) == 2 and len(st.mosaic_playing) == 2)
st.mosaic_paths = [None, None]
st.mosaic_playing = [False, False]

# estado prévio da captura que NÃO pode ser apagado pelo mosaico
st.bg_color = QColor(20, 30, 90)
st.bg_kind = "color"
st.cam_shape = "circle"
st.media_scale = 0.42
antes = (st.bg_kind, st.cam_shape, st.media_scale,
         st.bg_color.name(), st.show_camera, st.overlay_crono)

# --- motor: thread própria, submit barato, composição 2 faixas ---
win.chk_mosaic.setChecked(True)
pump(200)
eng = win._mosaic_engine
check("motor criado em thread própria (fora da GUI)",
      eng is not None and win._mosaic_thread.isRunning()
      and eng.thread() is not app.thread())
check("mosaico ligado e mutado ao ligar",
      st.mosaic_on is True and st.mosaic_muted is True)

try:
    from PySide6.QtMultimedia import QVideoFrame
    have_vframe = True
except Exception:
    have_vframe = False

if have_vframe:
    for i, col in enumerate((QColor(255, 0, 0), QColor(0, 0, 255))):
        img = QImage(1280, 720, QImage.Format_RGB32)
        img.fill(col)
        t0 = time.perf_counter()
        win._mosaic_submit_frame(i, QVideoFrame(img))
        dt = (time.perf_counter() - t0) * 1000
        check(f"submit faixa {i + 1} não converte na GUI (<5ms)",
              dt < 5, f"{dt:.2f}ms")
    pump(400)
    check("motor compôs o canvas 1280x720",
          st.mosaic_canvas is not None
          and st.mosaic_canvas.width() == 1280
          and st.mosaic_canvas.height() == 720)
    img = composite(win)
    check("composto interno 1280x720 com mosaico ligado",
          img.width() == 1280 and img.height() == 720,
          f"{img.width()}x{img.height()}")
    check("faixa 1 (esquerda) vermelha",
          img.pixelColor(320, 200).red() > 200
          and img.pixelColor(320, 200).green() < 80,
          img.pixelColor(320, 200).name())
    check("faixa 2 (direita) azul",
          img.pixelColor(960, 200).blue() > 200
          and img.pixelColor(960, 200).red() < 80,
          img.pixelColor(960, 200).name())
    # encaixe "ajustar inteiro" pelo motor
    win.combo_mosaic_fit.setCurrentIndex(
        win.combo_mosaic_fit.findData("fit"))
    pump(100)
    for i, col in enumerate((QColor(255, 0, 0), QColor(0, 0, 255))):
        img2 = QImage(1280, 720, QImage.Format_RGB32)
        img2.fill(col)
        # força aceite imediato (sem esperar o teto de fps)
        eng._last_accept_t[i] = 0.0
        win._mosaic_submit_frame(i, QVideoFrame(img2))
    pump(400)
    img = composite(win)
    check("fit: centro da faixa tem o vídeo",
          img.pixelColor(320, 360).red() > 200, img.pixelColor(320, 360).name())
    check("fit: topo da faixa fica escuro (sem distorcer)",
          img.pixelColor(320, 40).red() < 80, img.pixelColor(320, 40).name())
    win.combo_mosaic_fit.setCurrentIndex(
        win.combo_mosaic_fit.findData("crop"))
    pump(100)

# --- vídeos reais detalhados (testsrc2): 720p + 1080p ---
tmp = "/tmp/amedia-mosaic-test"
os.makedirs(tmp, exist_ok=True)
specs = [("v720.mp4", "1280x720"), ("v1080.mp4", "1920x1080"),
         ("vpesado.mp4", "2560x1440")]
paths = {}
if shutil.which("ffmpeg"):
    for name, size in specs:
        pth = os.path.join(tmp, name)
        if not os.path.isfile(pth):
            subprocess.run(
                ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi",
                 "-i", f"testsrc2=s={size}:r=30:d=5",
                 "-c:v", "libx264", "-preset", "ultrafast",
                 "-pix_fmt", "yuv420p", pth],
                check=False, timeout=120)
        if os.path.isfile(pth):
            paths[name] = pth

if len(paths) == 3:
    for i, name in enumerate(("v720.mp4", "v1080.mp4")):
        st.mosaic_frames[i] = None
        t0 = time.perf_counter()
        ok = win._mosaic_load(i, paths[name], play=True)
        dt = (time.perf_counter() - t0) * 1000
        check(f"inserir {name} sem bloquear a interface (<50ms)",
              ok is True and dt < 50, f"{dt:.1f}ms")
    end = time.time() + 10
    while time.time() < end and not all(
            f is not None for f in st.mosaic_frames):
        pump(100)
    check("2 vídeos reais decodificando (tiles nas 2 faixas)",
          all(f is not None and not f.isNull()
              and f.width() == 640 and f.height() == 720
              for f in st.mosaic_frames),
          str([None if f is None else (f.width(), f.height())
               for f in st.mosaic_frames]))
    check("sem erro nas faixas", st.mosaic_errors == ["", ""],
          str(st.mosaic_errors))
    check("vídeos inseridos nascem mutados (áudios reais)",
          st.mosaic_muted is True and all(
              a is None or a.isMuted() for a in win._mosaic_audios))
    check("carga do mosaico é contada", win._capture_media_load() >= 2.4,
          f"load={win._capture_media_load():.1f}")

    # responsividade da GUI com os 2 vídeos tocando + saída aberta
    win.btn_studio_open_outputs.click()
    pump(300)
    gaps = []
    last = [time.perf_counter()]
    gt = QTimer(win)
    gt.setInterval(10)

    def _tick():
        now = time.perf_counter()
        gaps.append((now - last[0]) * 1000)
        last[0] = now
    gt.timeout.connect(_tick)
    frames0 = list(eng.stats_frames_in)
    gt.start()
    end = time.time() + 2.5
    while time.time() < end:
        app.processEvents()
        time.sleep(0.002)
    gt.stop()
    gaps_sorted = sorted(gaps)
    p95 = gaps_sorted[int(len(gaps_sorted) * 0.95)] if gaps_sorted else 0
    fps = [(eng.stats_frames_in[i] - frames0[i]) / 2.5 for i in range(2)]
    print(f"INFO gui gap ms: med={median(gaps):.1f} p95={p95:.1f} "
          f"max={max(gaps) if gaps else 0:.1f} | fps faixas="
          f"{fps[0]:.0f}/{fps[1]:.0f} | motor compose med="
          f"{median(eng.stats_compose_ms):.2f}ms convert med="
          f"{median(eng.stats_convert_ms):.2f}ms", flush=True)
    check("GUI responsiva com 2 vídeos + saída (p95 do tick <120ms aqui)",
          p95 < 120, f"p95={p95:.1f}ms med={median(gaps):.1f}ms")
    check("faixas entregando frames ao motor (>10 fps cada)",
          fps[0] > 10 and fps[1] > 10, f"{fps[0]:.0f}/{fps[1]:.0f} fps")
    check("composição do motor rápida (<25ms mediano aqui)",
          median(eng.stats_compose_ms) < 25,
          f"med={median(eng.stats_compose_ms):.2f}ms")

    # vídeo pesado (>1080p): aviso discreto + teto de ritmo, sem travar
    st.mosaic_frames[0] = None
    win._mosaic_load(0, paths["vpesado.mp4"], play=True)
    end = time.time() + 10
    while time.time() < end and st.mosaic_frames[0] is None:
        pump(100)
    check("vídeo pesado 2560x1440 entra sem travar (tile pronto)",
          st.mosaic_frames[0] is not None)
    check("vídeo pesado sinalizado (aviso discreto)",
          eng.heavy[0] is True and st.mosaic_heavy[0] is True,
          f"fonte={eng.source_size[0]}")

    # pause/play de todos e por faixa
    win.btn_mosaic_pause_all.click()
    pump(150)
    check("pause de todos", st.mosaic_playing == [False, False])
    win._mosaic_toggle(1)
    pump(150)
    check("play só da faixa 2", st.mosaic_playing == [False, True],
          str(st.mosaic_playing))
    # volume/mudo próprios + desmutar manual + remutar ao inserir
    win.btn_mosaic_mute.setChecked(False)
    pump(80)
    check("desmutar manualmente funciona", st.mosaic_muted is False)
    win._mosaic_load(1, paths["v720.mp4"], play=True)
    pump(150)
    check("inserir vídeo novo volta a mutar",
          st.mosaic_muted is True and win.btn_mosaic_mute.isChecked())
    win.slider_mosaic_vol.setValue(55)
    pump(80)
    check("subir o volume desmuta (som manual do Alan)",
          st.mosaic_muted is False and st.mosaic_volume == 55)
    win._mosaic_force_muted()
else:
    print("AVISO ffmpeg indisponível — vídeos reais não testados aqui")

# arquivo inválido: aviso na faixa, sem derrubar o resto
win._mosaic_load(0, "/tmp/nao-existe-mosaico.mp4", play=True)
pump(150)
check("arquivo inválido gera aviso na faixa",
      bool(st.mosaic_errors[0]), st.mosaic_errors[0])
win._mosaic_clear(0)
pump(150)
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
check("mosaico pausado ao desligar", st.mosaic_playing == [False, False])
depois = (st.bg_kind, st.cam_shape, st.media_scale,
          st.bg_color.name(), st.show_camera, st.overlay_crono)
check("configurações da captura intactas (independência)",
      antes == depois, f"{antes} -> {depois}")
img = composite(win)
check("desligado: composto volta a 1920x1080",
      img.width() == 1920 and img.height() == 1080,
      f"{img.width()}x{img.height()}")
check("desligado: cena volta ao fundo anterior (sem faixas)",
      img.pixelColor(480, 300).name() == img.pixelColor(1440, 300).name(),
      f"{img.pixelColor(480, 300).name()} / "
      f"{img.pixelColor(1440, 300).name()}")

# janela menor sem corte horizontal
win.resize(1000, 700)
pump(400)
check("sem rolagem horizontal dos controles em 1000x700",
      win._controls_scroll.horizontalScrollBar().maximum() == 0,
      f"max={win._controls_scroll.horizontalScrollBar().maximum()}")

# motor para limpo
win._mosaic_engine_stop()
check("thread do motor para limpa", win._mosaic_thread is None)

print(flush=True)
if fails:
    print(f"{len(fails)} FALHA(S): {fails}", flush=True)
    os._exit(1)
print("TODOS OK", flush=True)
os._exit(0)
