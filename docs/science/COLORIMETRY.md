# Colorimetry methods
- CMF: analytic multi-lobe fit to CIE 1931 2-degree (Wyman, Sloan, Shirley, JCGT 2013). Not the CIE tables.
- XYZ = sum of CMF x power x width, midpoints at 1 nm or finer, power linear between samples. No extrapolation.
- Planckian radiator: c2 = 1.4388e-2 m K, 380-780 nm at 5 nm.
- CCT: nearest locus point in CIE 1960 (u,v): 301-point grid (900-22000 K), then golden-section in log T.
- Duv: signed distance to that point, positive above the locus. CCT is None if |Duv| > 0.05 or outside 1000-20000 K.
- Match score: 100 x (1 - 2.5 x mean absolute difference of 8 normalized band energies, 400-700 nm, 37.5 nm each),
  floored at 0, against a blackbody at the CCT. Not CRI, TLCI or TM-30.
- Limits: linear interpolation cannot recover peaks between samples; narrow lines need fine sampling.
  Uncertainty is not quantified.
