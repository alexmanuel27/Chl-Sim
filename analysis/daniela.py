import numpy as np, runpy, io, contextlib, os
from scipy.optimize import curve_fit
with contextlib.redirect_stdout(io.StringIO()): g=runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)),'crudo.py'))   # reutiliza la lectura de los CSV crudos
c, net90, raw18 = g['c'], g['net90'], g['raw18']
fl=lambda c,k,b: k*c/(1+b*c)
dan=lambda c,L,a,k,b: L*np.exp(-a*c)+fl(c,k,b)
p,cov=curve_fit(dan,c,raw18,p0=[45,0.23,45,0.15]); e=np.sqrt(np.diag(cov))
print("180° modelo de Daniela, todo libre: L=%.2f±%.1f a=%.4f±%.3f k=%.2f±%.1f b=%.4f±%.3f" % (p[0],e[0],p[1],e[1],p[2],e[2],p[3],e[3]))
print("   correlación entre a y k: %.2f" % (cov[1,2]/e[1]/e[2]))
a_ind=0.121*np.log(10)   # medida aparte en los canales 860/940 (sin fluorescencia), pasada a base e
q,cq=curve_fit(lambda c,L,k,b: dan(c,L,a_ind,k,b),c,raw18,p0=[45,45,0.15]); eq=np.sqrt(np.diag(cq))
print("180° con a fijada a la medida independiente (%.3f): L=%.2f k=%.2f±%.1f b=%.4f" % (a_ind,q[0],q[1],eq[1],q[2]))
for nombre,f,p0 in [("sin ordenada",fl,[57,.15]),("con ordenada",lambda c,o,k,b:o+fl(c,k,b),[15,57,.15])]:
    r,cr=curve_fit(f,c,net90,p0=p0); k=r[-2]
    print(f"90° neto, k·c/(1+b·c) {nombre}: k={k:.2f}  ->  cociente 180/90 = {p[2]/k:.2f} (Daniela)  {q[1]/k:.2f} (a independiente)")
for nombre,y in [("90°",net90),("180° (Daniela, sin fondo)",raw18-p[0]*np.exp(-p[1]*c))]:
    print(f"lectura máxima en {nombre}: {y.max():.0f}")
