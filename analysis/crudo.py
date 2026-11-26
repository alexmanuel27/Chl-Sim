import csv, glob, numpy as np, os
WL=[410,435,460,485,510,535,560,585,610,645,680,705,730,760,810,860,900,940]
conc={int(r['muestra']):float(r['concentracion_ug_mL']) for r in csv.DictReader(open('resultados/concentraciones.csv',encoding='utf-8-sig'))}
def sample(geo,n):
    reps=[]
    for f in sorted(glob.glob(f'dataCruda/{geo}/sample{n:02d}_*-spectrum.csv')):
        d={int(r['wavelength_nm']):float(r['mean_intensity']) for r in csv.DictReader(open(f))}
        reps.append([d[w] for w in WL])
    assert len(reps)==3, (geo,n,len(reps))
    return np.mean(reps,0)
def blank(geo):
    rows=[]
    for f in sorted(glob.glob(f'dataCruda/{geo}/blank*.csv')):
        for r in csv.reader(open(f)):
            if r[0]=='average': rows.append([float(x) for x in r[1:]])
    assert len(rows)==3
    return np.mean(rows,0)
c=np.array([conc[n] for n in range(1,21)]); i=WL.index
out={}
for geo in ['90°','180°']:
    B=blank(geo); S=np.array([sample(geo,n) for n in range(1,21)])
    out[geo]=(B,S)
    print(f"\n=== {geo}  blanco (etanol, LED encendido):  680={B[i(680)]:.1f}  645={B[i(645)]:.0f}  705={B[i(705)]:.0f}  810={B[i(810)]:.0f}  860={B[i(860)]:.0f}  940={B[i(940)]:.0f}")
    for w in [460,560,645,680,705,730,810,860,940]:
        print(f"   canal {w}: muestra 0.15 / blanco = {S[0,i(w)]/B[i(w)]:.3f}   muestra 3.0 / blanco = {S[-1,i(w)]/B[i(w)]:.3f}")
B90,S90=out['90°']; B18,S18=out['180°']
# transmisión de la luz del LED que se cuela, medida en canales sin absorción ni fluorescencia de clorofila
T=np.mean([S18[:,i(w)]/B18[i(w)] for w in (860,940)],0)
k=np.polyfit(c,-np.log10(T),1)[0]
print(f"\nTransmisión de la fuga a 180° (canales 860/940): de {T[0]:.3f} (0.15) a {T[-1]:.3f} (3.0)  -> absorbancia aparente {k:.3f} por µg/mL")
net90=S90[:,i(680)]-B90[i(680)]
raw18=S18[:,i(680)]; leak=B18[i(680)]*T; F18=raw18-leak
def slope(y,n=6): return np.polyfit(c[:n],y[:n],1)[0]
print("\n conc | 90° neto | 180° crudo | fuga estimada | 180° fluorescencia")
for j in range(20): print(f" {c[j]:4.2f} | {net90[j]:7.1f}  | {raw18[j]:8.1f}   | {leak[j]:8.1f}      | {F18[j]:7.1f}")
s90,s18r,s18f=slope(net90),slope(raw18),slope(F18)
print(f"\nPendiente inicial (6 primeras): 90°={s90:.1f}   180° crudo={s18r:.1f} (cociente {s18r/s90:.2f})   180° sin la fuga={s18f:.1f} (cociente {s18f/s90:.2f})")
q90=np.polyfit(c,net90,2); q18=np.polyfit(c,F18,2)
print(f"Curvatura relativa (pendiente en 3.0 / pendiente en 0): 90°={(q90[1]+2*q90[0]*3)/q90[1]:.2f}   180° sin fuga={(q18[1]+2*q18[0]*3)/q18[1]:.2f}")
print(f"Cociente 180°/90° punto a punto (sin fuga): " + ' '.join(f"{v:.2f}" for v in F18/net90))
