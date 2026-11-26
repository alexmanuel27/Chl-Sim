# Chl-Sim

3D simulation of light and chlorophyll fluorescence in a standard 10×10 mm spectrometry cuvette.
Everything is in `index.html` (plain JavaScript, no dependencies): open it in a browser.

## What it models

- A bare LED (point source, 4 cm away by default) lighting the cuvette through a circular window
  (12 mm diameter), 10×10×12 cells of 1 mm at the height of the windows.
- Beer-Lambert absorption by chlorophyll a (Soret band ~430 nm and Qy band ~663 nm), Fresnel loss at
  the entrance window and Rayleigh-like lateral scattering (∝ 1/λ⁴). White light is treated as three
  RGB channels.
- Fluorescence at ≈ 680 nm generated where light is absorbed, spreading and decaying in 3D.
- Two rotatable 3D views (beam and fluorescence) and a top-view fluorescence map (colour only, summed
  over height), each with an I min / I max colour scale. The map shows the subtotal of every row and
  column and the total of all rows and of all columns, all as % of the maximum (100 % = all light
  entering the window is absorbed and re-emitted).

The propagation speed slider only changes how fast the animation plays: the physics always runs in
identical fixed steps. Fluorescence units are relative, not calibrated to a sensor.

## Check

```bash
node tests/check.js
```

Needs Playwright with Chromium. It fails if the page logs errors, if the row and column totals differ,
or if changing the propagation speed changes the results.

## Analysis of the November 90° / 180° data

`analysis/` holds the scripts used to study why the 180° configuration gives a lower slope than 90°
with the AS7265X sensor. They read the raw data in `Fluorometer_paper_noviembre/` (from
`datos/Paquete_Daniela_noviembre_2026-11-16.zip` in the Fluorometer repository) and are run from
inside that folder:

| Script | What it does |
|---|---|
| `crudo.py` | Reads the raw CSVs; blue LED light leaking into every channel at 180° and its attenuation |
| `ceff.py` | Effective concentration of each sample from the measured blue absorbance; writes `medidas.json` |
| `salto.py` | Tests the jump between the blank and the first sample (concentration offset vs. other components) |
| `ab.py` | Re-absorption at 680 nm from the 680/730 ratio; kaolin files (needs `medidas.json`) |
| `daniela.py` | Refits the leak + saturation model for 180° and checks which parameters it can determine |
| `fit.py` | Offset + inner-filter fit of the digitised curves |
| `geom.py`, `full.py` | Geometry of a bare LED and sensor; geometry + inner filter + leak |

Run `ceff.py` before `ab.py`. Python 3 with NumPy and SciPy.
