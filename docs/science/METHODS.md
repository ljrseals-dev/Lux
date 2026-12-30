# Methods and limits
- XYZ: Wyman, Sloan, Shirley (2013) fit to CIE 1931 2-degree functions, not the tables.
- CCT/Duv: numerically refined nearest point on the Planckian locus, CIE 1960 UCS. Refused if |Duv| > 0.05 or outside 1000-20000 K.
- Flicker: percent = (max-min)/(max+min); index = area above mean / total area. Use whole cycles.
  Banding risk is a heuristic, not camera compatibility.
- Match score: 8 bands against a blackbody. Not a standard metric.
- CRI, TLCI, TM-30: NOT IMPLEMENTED. They need official sample datasets and reference vectors.
- Fixture profile JSON needs manufacturer, model, type, source, last_verified.
- Spectra need 400-700 nm coverage in steps of 20 nm or less. Nothing is interpolated or extrapolated.
- Sample at 20 or more points per flicker cycle: slower sampling can miss peaks and understate flicker.

Details: COLORIMETRY.md and REFERENCE_DATA.md. CCT is refined numerically (not just a sampled locus).
