import numpy as np
n=200; dx=10/n; xs=(np.arange(n)+.5)*dx; X,Y=np.meshgrid(xs,xs,indexing='ij')
e=d=3.0  # mm (supuesto: LED y sensor cerca de la cubeta)
# clorofila a: absorbancia por (ug/mL) por cm  (430 nm Soret ~0.125, banda del canal 680 ~0.045)
a430, a680 = 0.125, 0.045
rL = np.hypot(e+X, Y-5); geoL = (e+X)/rL**3
r180 = np.hypot(10+d-X, Y-5); g180 = (10+d-X)/r180**3
r90  = np.hypot(X-5, 10+d-Y);  g90  = (10+d-Y)/r90**3
def fluo(c, geo, path_mm):
    A_ex = a430*c*(X/10)        # filtro interno primario: el azul se gasta al avanzar desde el LED
    exc = geoL*10**(-A_ex)*a430*c
    return (exc*geo*10**(-a680*c*path_mm/10)).sum()   # filtro interno secundario: el rojo emitido se reabsorbe hasta salir
cs=np.linspace(0,3,21)
F90 =np.array([fluo(c,g90,10-Y) for c in cs]); F180=np.array([fluo(c,g180,10-X) for c in cs])
K=62/np.gradient(F90,cs)[1]           # escala: pendiente inicial de 90° = la tuya (62)
F90*=K; F180*=K
for L in [0,45,90]:
    leak = L*10**(-a680*cs)            # rojo del LED que cruza la muestra hasta el sensor de 180°
    obs180 = F180+leak
    s90 = np.polyfit(cs[:5],F90[:5],1)[0]; s180=np.polyfit(cs[:5],obs180[:5],1)[0]
    print(f"rojo del LED en 180° = {L:>2} u.a. -> pendiente inicial 90°={s90:5.1f}  180°={s180:5.1f}  cociente={s180/s90:.2f}"
          f" | curvatura (pendiente final/inicial) 90°={np.gradient(F90,cs)[-1]/np.gradient(F90,cs)[1]:.2f}  180°={np.gradient(obs180,cs)[-1]/np.gradient(obs180,cs)[1]:.2f}")
