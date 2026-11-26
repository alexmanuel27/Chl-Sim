import numpy as np
# Vista superior de la cubeta: x = profundidad desde la cara del LED (0-10 mm), y = ancho (0-10 mm)
# LED puntual a e mm antes de la cara de entrada, centrado. Sensor a d mm de la cara que mira.
# Emisión isotrópica, ópticamente delgado (sin absorción) -> solo geometría: 1/r² del LED a cada punto
# y 1/r² + coseno de cada punto al sensor.
n=400; xs=(np.arange(n)+.5)*10/n; X,Y=np.meshgrid(xs,xs,indexing='ij')
def ratio(e,d):
    exc = 1/((e+X)**2+(Y-5)**2) * (e+X)/np.sqrt((e+X)**2+(Y-5)**2)   # irradiancia del LED (con su coseno)
    r180 = np.hypot(10+d-X, Y-5); s180 = (10+d-X)/r180**3            # sensor en línea, detrás de la cubeta
    r90  = np.hypot(X-5, 10+d-Y);  s90  = (10+d-Y)/r90**3            # sensor al costado
    return (exc*s180).sum()/(exc*s90).sum(), exc
for e in [1,3,10]:
    print(f"LED a {e:>2} mm de la cubeta | " + "  ".join(f"sensor a {d:>2} mm: 180/90 = {ratio(e,d)[0]:.2f}" for d in [1,3,10,30]))
