# library/benchmarks

Reference data collected in run R-002 (benchmark-researcher, gate G1). All sources were retrieved on 2026-12-02. Records follow skill `provenance-and-units`. The files hold data only; no section properties (EI, GJ, EA) are computed here.

Per R-002 brief addendum 1, **metal tubes sold to framebuilders are the primary benchmark**. Carbon tube layups and frame stiffness data are secondary.

## Files

| File | Contents | Main IDs |
|---|---|---|
| `metal-tubesets.yaml` | Columbus tubes from the maker's tube-specification table (Life/Spirit, XCR, Zona steels; Hyperion Ti-3Al-2.5V), with OD, walls, butt and taper lengths and tube length. Complete gravel tubesets as sold to framebuilders (Columbus XCr Gravel, Life Gravel kit, Zona Gravel/CX, Zona 650B, Zona Adventure). Rene Herse x Kaisei all-road sets (Superlight, Mule, Oversize) with the seller's rider guidance. One Tange Prestige down tube and one Velospec tube. | `BM-COL-*`, `BM-SET-*`, `BM-TANGE-*`, `BM-VELOSPEC-*` |
| `metal-grades.yaml` | Strength, modulus, density and fatigue data for Columbus (Zona/25CrMo4, Cromor, OMNICROM, XCr), Reynolds (853, 631, 725, 921, 953, 525, 931), Velospec, Kaisei (grade unknown), generic 4130 (literature) and Ti-3Al-2.5V (TIMET, Alleima, Reynolds). Has a `conflicts` section. | `MAT-*` |
| `carbon-tubes.yaml` | 11 Rock West Composites bicycle tubes: ID, OD, wall, length, mass, ply-by-ply layup (inside to outside) and Rock West's own CLT laminate properties. These are validation cases for our CLT code. | `BM-RWC-*` |
| `frame-stiffness.yaml` | Test-method definitions (TOUR 2024, TOUR 2018, the TOUR aggregate as reported by CyclingAbout, Rinard 1995, Cyclingnews/Silverstone 2026) and datasets: TOUR averages and ranges by frame material, TOUR's 15 stiffest gravel bikes, old-protocol gravel values, and Rinard's 62-frame deflection table. | `METHOD-*`, `BM-FS-*` |

## How to use

- Columbus butted tubes: `wall: [end1, centre, end2]` and `butt_profile: [L1, T1, LC, T2, L2]` (butt, taper, centre, taper, butt) in mm. On every row the profile adds up to the tube length. Columbus does not say which physical end is end 1.
- Compare frame stiffness values only when they share a `method` ID. Protocols differ in load, fixture and unit, and they differ even between versions of the TOUR protocol.
- Rock West CLT values are the maker's own calculations, with units assumed to be psi. They check our code against Rock West's code, not against measured reality.

## Coverage gaps

1. **Reynolds**: Reynolds publishes no tube dimension tables, only material data.
2. **Dedacciai, Tange, True Temper, Nova, Framebuilder Supply, Ceeway**: no usable tube tables were found. There is one Tange tube.
3. **Kaisei**: ODs and wall profiles are known, but butt lengths, tube lengths and the steel grade are not.
4. **Butt lengths in the gravel sets**: the retailer gravel-set listings give no butt lengths. Where a set tube matches a row in the Columbus table it is linked; the match is our inference. The Zona gravel sets mostly lack wall thicknesses.
5. **Rider-weight guidance**: no maker or supplier publishes a numeric rider-weight rating for these tubes. The only guidance found is qualitative, from Rene Herse. Seven Cycles' weight chart is an image that could not be read.
6. **Titanium**: only Columbus Hyperion has published walls and butts. Hyperion stay dimensions in the 2024 Ti catalogue PDF conflict with the website.
7. **Aluminium**: not collected (optional).
8. **Material data**: tube makers do not publish E, G, Poisson's ratio or fatigue data. Literature values are used and flagged. The Ti modulus conflicts between sources (115 vs 95–105 GPa).
9. **Frame stiffness**: there are no numeric titanium gravel values. There is one steel gravel value (VSF GX-500). Per-bike saddle compliance values for gravel frames were not extracted, and some magazine tables exist only as images.
10. **Carbon tubes**: there is no test data and no ply properties, and only one supplier (Rock West) was covered.
