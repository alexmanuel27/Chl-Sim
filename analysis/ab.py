import numpy as np, runpy, io, contextlib, json, glob, csv, os, subprocess
with contextlib.redirect_stdout(io.StringIO()): g=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),'crudo.py'))
B90,S90=g['out']['90°']; i=g['i']; ce=np.array(json.load(open('medidas.json'))['ceff'])
net=S90-B90; R=net[:,i(680)]/net[:,i(730)]
k=np.polyfit(ce, np.log10(R),1)[0]
print(f"(B) cociente 680/730 a 90°: {R[0]:.3f} (c_ef {ce[0]:.2f}) -> {R[-1]:.3f} (c_ef {ce[-1]:.2f}); "
      f"absorbancia extra a 680 frente a 730 en el camino de salida = {-k:.4f} por µg/mL")
def eps(l): dB=l-430; dR=l-663; return 120000*np.exp(-dB*dB/648)+90000*np.exp(-dR*dR/392)
for l in (680,685): print(f"    modelo: absorbancia a {l} nm = {eps(l)/0.8935e6:.4f} por µg/mL·cm  -> en ~0.5 cm de salida = {0.5*eps(l)/0.8935e6:.4f}")
print("\n(A) archivos del experimento de caolín:")
for f in sorted(glob.glob('kaolin/kaolin+extracto/*/*'))[:12]: print('   ', f)
print('    ...', len(glob.glob('kaolin/kaolin+extracto/*/*')), 'archivos')
