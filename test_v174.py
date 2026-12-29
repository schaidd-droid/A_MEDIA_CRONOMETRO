#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Testes v1.8.0 (Windows): produção máxima Monitor B — pacing
sincronizado das verticais, composto direto + overlay cacheado,
modo produção adaptativo, diagnóstico p95.
Rodar: QT_QPA_PLATFORM=offscreen python test_v174.py"""
import os, statistics, sys, time
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("HOME", "/tmp/amedia-test-home")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PySide6.QtCore import QSize, QThread
from PySide6.QtGui import QColor, QImage
from PySide6.QtMultimedia import QVideoFrame, QVideoFrameFormat
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
app = QApplication([])
import A_Media_Cronometro as C
fails = []
def check(name, cond, extra=""):
    print(("OK  " if cond else "FALHA ") + name + (f"  {extra}" if extra else ""), flush=True)
    if not cond: fails.append(name)
def pump(ms=300):
    end = time.time() + ms/1000
    while time.time() < end:
        app.processEvents(); QTest.qWait(5)
def make_frame(w,h,fmt="Format_NV12"):
    PF=QVideoFrameFormat.PixelFormat
    f=QVideoFrame(QVideoFrameFormat(QSize(w,h),getattr(PF,fmt)))
    f.map(QVideoFrame.MapMode.WriteOnly)
    for pl in range(f.planeCount()):
        mv=memoryview(f.bits(pl)); mv[:]=bytes([90+pl*50])*len(mv)
    f.unmap(); return f
def pct(v,p):
    v=sorted(v); return v[min(len(v)-1,int(p/100*len(v)))] if v else 0

check("versão é 1.8.0", C.APP_VERSION=="1.8.0", C.APP_VERSION)

# pacing: 2 verticais 30fps defasadas 16ms -> ~30 saidas/s juntas
eng=C._MosaicEngine(); th=QThread(); eng.moveToThread(th)
th.started.connect(eng.start); th.start(QThread.Priority.HighPriority)
outs=[]; eng.frame_ready.connect(lambda c,t,g: outs.append(time.time()))
eng.set_enabled(True)
f=[make_frame(1080,1920), make_frame(1080,1920,"Format_YUV420P")]
start=time.time(); nxt=[start,start+0.016]
while time.time()-start<3:
    now=time.time()
    for i in range(2):
        if now>=nxt[i]: eng.submit_frame(i,f[i]); nxt[i]+=1/30
    app.processEvents(); time.sleep(0.0005)
iv=[(b-a)*1000 for a,b in zip(outs[2:],outs[3:])]
check("pacing: ~30 apresentações/s (não 60)", 25 <= len(outs)/3 <= 34, f"{len(outs)/3:.1f}/s")
check("pacing: intervalo p50 ~33ms", 28 <= pct(iv,50) <= 40, f"p50={pct(iv,50):.1f}")
check("pacing: p95 regular <45ms", pct(iv,95) < 45, f"p95={pct(iv,95):.1f} p99={pct(iv,99):.1f}")
check("stats p95 registradas", len(eng.stats_present_ms)>50)
# escala adaptativa
w,h=eng.set_scale(0.5); pump(200)
check("modo produção 50%: canvas menor", (w,h)==(638,360), f"{w}x{h}")
check("layout acompanha escala", sum(eng.layout()[2])>=w-2, str(eng.layout()[2]))
w,h=eng.set_scale(1.0); pump(200)
check("volta a 100%", (w,h)==(C.MOSAIC_CANVAS_W,C.MOSAIC_CANVAS_H))
th.quit(); th.wait(1500)

# janela: composto direto + overlay cacheado + adaptativo
win=C.CronometroApp(); win.resize(1440,900); win.show(); pump(600)
check("sem rolagem horizontal 1440x900", win._controls_scroll.horizontalScrollBar().maximum()==0)
st=win.capture; st.mosaic_on=True
canvas=QImage(1278,720,QImage.Format_RGB32); canvas.fill(QColor(30,60,90))
tile=QImage(426,720,QImage.Format_RGB32); tile.fill(QColor(80,40,40))
st.mosaic_canvas=canvas; st.mosaic_paths=["a.mp4","b.mp4"]; st.mosaic_frames=[tile,tile]
st.overlay_crono=False; st.overlay_clock=False
win.footer_cap_active=False; win._cap_composite_t=0
comp=win._get_capture_composite_frame()
check("sem overlay: canvas direto (zero cópia)", comp is canvas)
st.overlay_crono=True; win._cap_composite_t=0
comp=win._get_capture_composite_frame()
check("com overlay: composto 1278x720", comp is not None and (comp.width(),comp.height())==(1278,720))
ov1=win._overlay_layer_img
win._cap_composite_t=0; st.mosaic_canvas=QImage(1278,720,QImage.Format_RGB32)
comp2=win._get_capture_composite_frame()
check("overlay cacheado entre frames", win._overlay_layer_img is ov1)
win._apply_prod_level(1)
check("nível produção aplicado", win._prod_level==1)
win._apply_prod_level(0)
win._perf_diag_tick()
check("diagnóstico com p95/produção", win.lbl_perf_b.text().startswith("Monitor B:"), win.lbl_perf_b.text())
print()
if fails: print("FALHAS:",fails); sys.exit(1)
print("TODOS OK",flush=True); os._exit(0)
