import numpy as np, runpy, io, contextlib, os
with contextlib.redirect_stdout(io.StringIO()): g=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),'crudo.py'))
c=g['c']; B90,S90=g['out']['90°']; B18,S18=g['out']['180°']; i=g['i']; WL=g['WL']
# 1) absorbancia del azul medida a 180° (canales 860/940, sin fluorescencia): ¿pasa por cero en c=0?
A=-np.log10(np.mean([S18[:,i(w)]/B18[i(w)] for w in (860,940)],0))
for n in (6,10,20):
    k,a0=np.polyfit(c[:n],A[:n],1); print(f"absorbancia azul, {n} primeras: pendiente={k:.4f}/(µg/mL)  ordenada={a0:.4f}  -> desfase = {a0/k:+.2f} µg/mL")
# 2) fluorescencia 90° neta: ¿dónde corta el eje?
F=S90[:,i(680)]-B90[i(680)]
for n in (4,6,10):
    k,f0=np.polyfit(c[:n],F[:n],1); print(f"fluorescencia 90°, {n} primeras: pendiente={k:.1f}  ordenada={f0:.1f}  -> desfase = {f0/k:+.2f} µg/mL")
# 3) ¿el salto tiene la forma espectral de la clorofila? espectro neto a 90° normalizado al canal 680
print("\nespectro neto a 90° / canal 680 (muestra - blanco):")
print("          " + " ".join(f"{w:>6}" for w in WL[8:]))
for j in (0,1,5,19):
    net=S90[j]-B90; print(f"  {c[j]:4.2f}  " + " ".join(f"{v:6.3f}" for v in net[8:]/net[i(680)]))
