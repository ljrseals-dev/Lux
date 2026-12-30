# LUX M3: Scientific Colorimetry and Reference Conformance (draft PR text)
- Base: uploaded Lux-main.zip, SHA-256 aadcab90fcb3fc7d2890159eef45cfe4c1ea4aa6deb0f6eeb76d8261d01887b8.
  Stated M2 merge SHA 148b2ec9b13b313766d4d11fcf7466f0a64eb91e: NOT VERIFIED (ZIP has no git history).
- Branch, head SHA, PR, CI run IDs: NOT RUN. Python 3.8 and 3.13: NOT RUN.
- Independent falsification review: NOT RUN.
- CIE table comparison: BLOCKED (tool: tools/compare_cmf.py).
## Before
```
worst CCT rel error 0.5006% at 12200 K
1000 -> None
5600 -> 5626.789013766614
20000 -> None
10 nm dx -0.00006 dy -0.00005 score 97.87
20 nm dx -0.00047 dy -0.00029 score 96.89
A 0.4463814169099785 0.4084854412556865
E 0.33306509416559377 0.3335523682850802
```
## After
```
worst CCT rel error 0.0000% at 4200 K
1000 -> 1000.000002101628
5600 -> 5599.99984294069
20000 -> 20000.0
10 nm dx 0.00001 dy 0.00001 score 100.00
20 nm dx 0.00006 dy 0.00005 score 99.99
A 0.44638322912001754 0.40848708434161396
E 0.33305730615115603 0.33354476309365516
```
## Compatibility
Signatures unchanged. CCT, Duv and score values shift. Exact 1000 and 20000 K now return a CCT.
match_score() now raises ValueError without 400-700 nm coverage. Import and analysis are slower.
The narrow-band width heuristic in engine.py is still sample-count based (not changed here).
