import numpy as np, runpy, io, contextlib, json, os
with contextlib.redirect_stdout(io.StringIO()): g=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),'crudo.py'))
c=g['c']; B90,S90=g['out']['90°']; B18,S18=g['out']['180°']; i=g['i']
T=np.mean([S18[:,i(w)]/B18[i(w)] for w in (860,940)],0); A=-np.log10(T)
F90=S90[:,i(680)]-B90[i(680)]; R18=S18[:,i(680)]
for n in (6,20):
    k,f0=np.polyfit(A[:n],F90[:n],1); print(f"fluorescencia 90° frente a absorbancia azul medida ({n} primeras): pendiente={k:.0f}  ordenada={f0:+.1f}")
ceff=A/0.1343   # misma absorción por µg/mL que usa el simulador a 430 nm
print("\n nominal  c_efectiva(por absorción)")
for a,b in zip(c,ceff): print(f"  {a:4.2f}    {b:4.2f}")
json.dump({'c':c.tolist(),'ceff':ceff.tolist(),'F90':F90.tolist(),'R18':R18.tolist(),'B90':float(B90[i(680)]),'B18':float(B18[i(680)])},open('medidas.json','w'))
