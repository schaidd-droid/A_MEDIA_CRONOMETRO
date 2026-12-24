#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes do mosaico 2 vídeos + foto/fundo/texto (v1.6.1).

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


check("versão é 1.6.4", C.APP_VERSION == "1.6.4", C.APP_VERSION)
check("mosaico: 2 vídeos + 3º espaço (1278x720, faixa 426)",
      C.MOSAIC_LANES == 2 and C.MOSAIC_SPACES == 3
      and C.MOSAIC_CANVAS_W == 1278 and C.MOSAIC_LANE_W == 426)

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
check("controles: 2 vídeos + 3º espaço foto/fundo/texto",
      len(win._mosaic_lbls) == 2 and len(st.mosaic_paths) == 2
      and "Vídeo 1" in win._mosaic_header.text()
      and hasattr(win, "edit_mosaic_panel_text")
      and hasattr(win, "btn_mosaic_panel_pick"))
check("áudio de cada vídeo nasce MUTADO (independente)",
      st.mosaic_muteds == [True, True]
      and len(win._mosaic_btns_mute) == 2
      and len(win._mosaic_sliders_vol) == 2
      and all(b.isChecked() and b.text() == "🔇"
              for b in win._mosaic_btns_mute))
check("limites por pixels totais (vertical = horizontal equivalente)",
      C._mosaic_frame_limits(720, 1280) == C._mosaic_frame_limits(1280, 720)
      and C._mosaic_frame_limits(1080, 1920) == (0.040, False)
      and C._mosaic_frame_limits(1440, 2560) == (0.050, True)
      and C._mosaic_frame_limits(2160, 3840) == (0.066, True)
      and C._mosaic_frame_limits(3840, 2160) == (0.066, True))

# --- migração segura: estado antigo com 3 vídeos ---
st.mosaic_paths = ["/tmp/a.mp4", "/tmp/b.mp4", "/tmp/c.mp4"]
st.mosaic_frames = [None, None, None]
st.mosaic_errors = ["", "", ""]
st.mosaic_playing = [True, False, True]
win._mosaic_normalize_state()
check("migração 3->2 mantém os 2 primeiros, sem crash",
      st.mosaic_paths == ["/tmp/a.mp4", "/tmp/b.mp4"]
      and len(st.mosaic_frames) == 2 and len(st.mosaic_playing) == 2)
# estado v1.6.0 sem campos do 3º espaço: normalize cria os padrões
for _k in ("mosaic_panel_path", "mosaic_panel_text", "mosaic_panel_bg",
           "mosaic_panel_tile", "mosaic_panel_font"):
    if hasattr(st, _k):
        delattr(st, _k)
win._mosaic_normalize_state()
check("migração v1.6.0: 3º espaço ganha padrões sem crash",
      st.mosaic_panel_path is None and st.mosaic_panel_text == ""
      and st.mosaic_panel_font == 54
      and st.mosaic_panel_bg.isValid())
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
check("mosaico ligado e os dois mutados ao ligar",
      st.mosaic_on is True and st.mosaic_muteds == [True, True])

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
    check("motor compôs o canvas 1278x720",
          st.mosaic_canvas is not None
          and st.mosaic_canvas.width() == 1278
          and st.mosaic_canvas.height() == 720)
    img = composite(win)
    check("composto interno 1278x720 com mosaico ligado",
          img.width() == 1278 and img.height() == 720,
          f"{img.width()}x{img.height()}")
    check("faixa 1 (esquerda) vermelha",
          img.pixelColor(213, 200).red() > 200
          and img.pixelColor(213, 200).green() < 80,
          img.pixelColor(213, 200).name())
    check("faixa 2 (meio) azul",
          img.pixelColor(639, 200).blue() > 200
          and img.pixelColor(639, 200).red() < 80,
          img.pixelColor(639, 200).name())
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
          img.pixelColor(213, 360).red() > 200, img.pixelColor(213, 360).name())
    check("fit: topo da faixa fica escuro (sem distorcer)",
          img.pixelColor(213, 40).red() < 80, img.pixelColor(213, 40).name())
    win.combo_mosaic_fit.setCurrentIndex(
        win.combo_mosaic_fit.findData("crop"))
    pump(100)

# --- v1.6.1: 3º espaço foto/fundo/texto dinâmico (cacheado) ---
def _count_color(img, x0, x1, pred):
    n = 0
    for y in range(0, img.height(), 3):
        for x in range(x0, x1, 3):
            if pred(img.pixelColor(x, y)):
                n += 1
    return n

win._mosaic_panel_set_bg(QColor(0, 170, 0))
win.edit_mosaic_panel_text.setPlainText("Olá telão")
pump(300)
img = composite(win)
check("3º espaço (direita) mostra o fundo verde",
      img.pixelColor(1250, 30).green() > 120
      and img.pixelColor(1250, 30).red() < 80,
      img.pixelColor(1250, 30).name())
check("texto dinâmico aparece no 3º espaço (pixels brancos)",
      _count_color(img, 860, 1270,
                   lambda c: c.red() > 220 and c.green() > 220
                   and c.blue() > 220) > 20)
check("texto não vaza para os vídeos (faixa 1 sem branco do texto)",
      _count_color(img, 10, 420,
                   lambda c: c.red() > 220 and c.green() > 220
                   and c.blue() > 220) == 0)
_base0 = st.mosaic_panel_base_renders
_text0 = st.mosaic_panel_text_renders
pump(500)
img = composite(win)
check("cache: sem redesenho do 3º espaço por frame",
      st.mosaic_panel_base_renders == _base0
      and st.mosaic_panel_text_renders == _text0,
      f"base={st.mosaic_panel_base_renders} texto="
      f"{st.mosaic_panel_text_renders}")
# texto muda ao vivo + cor + tamanho (só texto re-renderiza)
win.edit_mosaic_panel_text.setPlainText("AO VIVO")
win._mosaic_panel_set_text_color(QColor(255, 220, 0))
win.btn_mosaic_panel_font_plus.click()
pump(300)
img = composite(win)
check("texto ao vivo com cor nova (amarelo no 3º espaço)",
      _count_color(img, 860, 1270,
                   lambda c: c.red() > 200 and c.green() > 170
                   and c.blue() < 90) > 20)
check("fonte do texto aumentou pelo botão +",
      st.mosaic_panel_font == 58
      and win.lbl_mosaic_panel_font.text() == "58")
check("mudar texto/cor/fonte NÃO re-renderiza a base (cache)",
      st.mosaic_panel_base_renders == _base0
      and st.mosaic_panel_text_renders > _text0)
# foto no 3º espaço: crop preenche, fit mostra fundo, remover volta
_photo = QImage(1200, 600, QImage.Format_RGB32)
_photo.fill(QColor(230, 0, 200))
_photo_path = "/tmp/amedia-mosaic-foto.png"
_photo.save(_photo_path)
check("carregar foto do 3º espaço", win._mosaic_panel_load(_photo_path)
      is True and st.mosaic_panel_path == _photo_path)
pump(300)
img = composite(win)
check("foto crop preenche o 3º espaço (magenta no canto)",
      img.pixelColor(1250, 30).red() > 180
      and img.pixelColor(1250, 30).blue() > 140,
      img.pixelColor(1250, 30).name())
win.combo_mosaic_panel_fit.setCurrentIndex(
    win.combo_mosaic_panel_fit.findData("fit"))
pump(300)
img = composite(win)
check("foto inteira: fundo verde aparece acima da foto",
      img.pixelColor(1065, 25).green() > 120
      and img.pixelColor(1065, 25).red() < 80,
      img.pixelColor(1065, 25).name())
check("foto inteira: centro continua magenta",
      img.pixelColor(1065, 360).red() > 180,
      img.pixelColor(1065, 360).name())
win.btn_mosaic_panel_clear.click()
pump(300)
img = composite(win)
check("remover foto volta ao fundo com texto",
      st.mosaic_panel_path is None
      and img.pixelColor(1250, 30).green() > 120,
      img.pixelColor(1250, 30).name())
check("foto inválida gera aviso sem derrubar",
      win._mosaic_panel_load("/tmp/nao-existe-foto.png") is False
      and bool(st.mosaic_panel_error))
st.mosaic_panel_error = ""
win._mosaic_refresh_ui()
# alinhamento do texto (topo x base)
win.edit_mosaic_panel_text.setPlainText("TOPO")
win.combo_mosaic_panel_align.setCurrentIndex(
    win.combo_mosaic_panel_align.findData("top"))
pump(300)
img = composite(win)
_top = _count_color(img, 860, 1270,
                    lambda c: c.red() > 200 and c.green() > 170
                    and c.blue() < 90)
check("texto alinhado no topo aparece", _top > 10, f"px={_top}")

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
              and f.width() == 426 and f.height() == 720
              for f in st.mosaic_frames),
          str([None if f is None else (f.width(), f.height())
               for f in st.mosaic_frames]))
    check("sem erro nas faixas", st.mosaic_errors == ["", ""],
          str(st.mosaic_errors))
    check("vídeos inseridos nascem mutados (áudios reais, por faixa)",
          st.mosaic_muteds == [True, True] and all(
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
    # v1.6.4: volume/mudo INDEPENDENTE por vídeo
    win._mosaic_btns_mute[0].setChecked(False)
    pump(80)
    check("desmutar só o Vídeo 1 (Vídeo 2 continua mudo)",
          st.mosaic_muteds == [False, True]
          and (win._mosaic_audios[0] is None
               or not win._mosaic_audios[0].isMuted())
          and (win._mosaic_audios[1] is None
               or win._mosaic_audios[1].isMuted()),
          str(st.mosaic_muteds))
    win._mosaic_sliders_vol[1].setValue(55)
    pump(80)
    check("subir volume do Vídeo 2 desmuta só ele, volume próprio",
          st.mosaic_muteds == [False, False]
          and st.mosaic_volumes[1] == 55
          and st.mosaic_volumes[0] == 80,
          f"{st.mosaic_muteds} {st.mosaic_volumes}")
    win._mosaic_load(1, paths["v720.mp4"], play=True)
    pump(150)
    check("trocar o Vídeo 2 remuta só ele (Vídeo 1 segue com som)",
          st.mosaic_muteds == [False, True]
          and win._mosaic_btns_mute[1].isChecked()
          and not win._mosaic_btns_mute[0].isChecked(),
          str(st.mosaic_muteds))
    win._mosaic_load(0, paths["v720.mp4"], play=True)
    pump(150)
    check("trocar o Vídeo 1 remuta só ele",
          st.mosaic_muteds == [True, True], str(st.mosaic_muteds))
    win._mosaic_force_muted()

    # --- v1.6.4: matriz qualquer vídeo/resolução/formato ---
    # vertical de celular, horizontal, 4K, 60 fps, HEVC 10-bit e
    # rotação de metadados: ajuste automático, faixa estável
    # 426x720, conversão leve por planos, GUI responsiva.
    import struct as _struct
    def _gen(name, size, fps=30, codec="libx264", pix="yuv420p",
             extra=None):
        pth = os.path.join(tmp, name)
        if not os.path.isfile(pth):
            cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi",
                   "-i", f"testsrc2=s={size}:r={fps}:d=5",
                   "-c:v", codec, "-preset", "ultrafast",
                   "-pix_fmt", pix]
            if extra:
                cmd += extra
            subprocess.run(cmd + [pth], check=False, timeout=180)
        return pth if os.path.isfile(pth) else None

    def _rotated(name, base_pth):
        pth = os.path.join(tmp, name)
        if not os.path.isfile(pth) and base_pth:
            data = bytearray(open(base_pth, "rb").read())
            i = data.find(b"tkhd")
            if i > 0:
                m = (i - 4) + 48
                data[m:m + 36] = _struct.pack(
                    ">9i", 0, 0x10000, 0, -0x10000, 0, 0, 0, 0,
                    0x40000000)
                open(pth, "wb").write(data)
        return pth if os.path.isfile(pth) else None

    _matrix = [
        ("vertical 720x1280", _gen("vert720.mp4", "720x1280"),
         (720, 1280), 0.033, False),
        ("vertical 1080x1920", _gen("vert1080.mp4", "1080x1920"),
         (1080, 1920), 0.040, False),
        ("vertical pesado 1440x2560", _gen("vert1440.mp4", "1440x2560"),
         (1440, 2560), 0.050, True),
        ("vertical 1080x1920 60fps",
         _gen("vert1080_60.mp4", "1080x1920", fps=60),
         (1080, 1920), 0.040, False),
        ("vertical HEVC 10-bit",
         _gen("vert_hevc.mp4", "1080x1920", codec="libx265",
              pix="yuv420p10le", extra=["-tag:v", "hvc1"]),
         (1080, 1920), 0.040, False),
        ("horizontal 4K 3840x2160", _gen("h4k.mp4", "3840x2160"),
         (3840, 2160), 0.066, True),
        ("celular guardado deitado (rotação 90)",
         _rotated("vert_rot90.mp4", paths["v1080.mp4"]),
         (1080, 1920), 0.040, False),
    ]
    for _label, _pth, _src, _dt, _heavy in _matrix:
        if not _pth:
            print(f"AVISO matriz {_label}: arquivo não gerado aqui")
            continue
        eng.stats_convert_ms.clear()
        _plane0 = list(eng.stats_plane_converts)
        _tile_sizes = set()
        for i in range(2):
            st.mosaic_frames[i] = None
            t0 = time.perf_counter()
            win._mosaic_load(i, _pth, play=True,
                             delay_ms=20 + i * 250)
            _ins = (time.perf_counter() - t0) * 1000
        end = time.time() + 12
        while time.time() < end and not all(
                f is not None for f in st.mosaic_frames):
            pump(80)
            for f in st.mosaic_frames:
                if f is not None:
                    _tile_sizes.add((f.width(), f.height()))
        _gaps = []
        _last = [time.perf_counter()]
        _gt = QTimer(win)
        _gt.setInterval(10)
        _gt.timeout.connect(
            lambda: (_gaps.append(
                (time.perf_counter() - _last[0]) * 1000),
                _last.__setitem__(0, time.perf_counter())))
        _f0 = list(eng.stats_frames_in)
        _gt.start()
        _end = time.time() + 2.0
        while time.time() < _end:
            app.processEvents()
            time.sleep(0.002)
            for f in st.mosaic_frames:
                if f is not None:
                    _tile_sizes.add((f.width(), f.height()))
        _gt.stop()
        _fps = [(eng.stats_frames_in[i] - _f0[i]) / 2.0
                for i in range(2)]
        _gs = sorted(_gaps)
        _p95 = _gs[int(len(_gs) * 0.95)] if _gs else 0
        print(f"INFO matriz {_label}: fps={_fps[0]:.0f}/{_fps[1]:.0f} "
              f"convert med={median(eng.stats_convert_ms):.2f}ms "
              f"gui med={median(_gaps):.1f} p95={_p95:.1f} "
              f"min_dt={eng.lane_min_dt} src={eng.source_size}",
              flush=True)
        check(f"matriz {_label}: tiles prontos 426x720 estáveis",
              all(f is not None and f.width() == 426
                  and f.height() == 720 for f in st.mosaic_frames)
              and _tile_sizes == {(426, 720)},
              str(_tile_sizes))
        check(f"matriz {_label}: ajuste travado na inserção",
              eng.lane_min_dt == [_dt, _dt]
              and eng.source_size == [_src, _src]
              and eng.heavy == [_heavy, _heavy],
              f"dt={eng.lane_min_dt} src={eng.source_size} "
              f"heavy={eng.heavy}")
        check(f"matriz {_label}: conversão leve por planos",
              all(eng.stats_plane_converts[i] > _plane0[i]
                  for i in range(2))
              and median(eng.stats_convert_ms) < 12,
              f"med={median(eng.stats_convert_ms):.2f}ms "
              f"planos={eng.stats_plane_converts}")
        check(f"matriz {_label}: GUI responsiva (p95 <120ms aqui)",
              _p95 < 120 and _fps[0] > 8 and _fps[1] > 8,
              f"p95={_p95:.1f}ms fps={_fps[0]:.0f}/{_fps[1]:.0f}")
        win._mosaic_pause_all()
        pump(150)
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
