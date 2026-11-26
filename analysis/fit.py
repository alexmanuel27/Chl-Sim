import numpy as np
from scipy.optimize import curve_fit
c = np.round(np.arange(1,21)*0.15,2)
# valores leídos a ojo de la figura (media de 3 adquisiciones), ±1 u.a.
y90  = np.array([24.5,33,39.5,46.7,53,60,66.5,72.7,85,91.3,96,100.5,103.5,106.7,110.7,120.7,122.7,129.3,125.5,131.3])
y180 = np.array([64.3,69,72.5,76.2,79.4,82.5,86.5,89.6,96,100,103.5,105.7,107.3,108.8,111.7,117.4,118.2,122.8,117.7,123.4])
f = lambda c,b,k,a: b + k*c*np.exp(-a*c)   # offset + señal lineal x atenuación por filtro interno
for name,y in [('90 ',y90),('180',y180)]:
    p,cov = curve_fit(f,c,y,p0=[10,50,0.1]); e=np.sqrt(np.diag(cov))
    r = y-f(c,*p); r2 = 1-np.sum(r**2)/np.sum((y-y.mean())**2)
    lin = np.polyfit(c[:6],y[:6],1)
    print(f"{name}: offset b={p[0]:.1f}±{e[0]:.1f}  sensibilidad k={p[1]:.1f}±{e[1]:.1f} u.a./(ug/mL)  curvatura a={p[2]:.3f}±{e[2]:.3f} mL/ug  R2={r2:.4f}")
    print(f"     recta 6 primeros: pendiente={lin[0]:.1f}  intercepto={lin[1]:.1f}")
    print("     residuos:", ' '.join(f"{v:+.1f}" for v in r))
r90 = y90-f(c,*curve_fit(f,c,y90,p0=[10,50,.1])[0]); r180 = y180-f(c,*curve_fit(f,c,y180,p0=[10,50,.1])[0])
print(f"correlacion de residuos 90 vs 180: {np.corrcoef(r90,r180)[0,1]:.2f}")
