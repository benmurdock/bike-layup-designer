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

## R-009 additions (2026-12-03): steel road and MTB benchmark set (D-023)

New file `steel-road-mtb.yaml` (IDs `BM-SRM-*`, plus a few `MAT-*` records in its `material_records` section). It holds the steel tubes the comparison tool (`docs/comparison-method.md`) shows as **road** and **mountain-bike** benchmarks. Every tube has `tube_type` and `discipline` as lists. The discipline comes only from a maker or seller label, and that label is quoted in `discipline_evidence`. Each tube also has an `era` (`current` or `historical`). Rows with a `ref:` field reuse an existing `metal-tubesets.yaml` record for their dimensions. The comparison code must resolve these refs (see `runs/R-009/scripts/check_steel_benchmarks.py`).

### Coverage (number of tube records; a tube with two labels counts in both columns)

Produced by `runs/R-009/scripts/check_steel_benchmarks.py`.

| Tube | road (all) | MTB (all) | gravel | road (current only) | MTB (current only) |
|---|---|---|---|---|---|
| TT | 5 | 7 | 0 | 4 | 3 |
| DT | 6 | 8 | 0 | 5 | 5 |
| ST | 3 | 5 | 0 | 3 | 2 |
| HT | 4 | 4 | 0 | 4 | 1 |
| CS | 5 | 5 | 2 | 5 | 2 |
| SS | 3 | 8 | 3 | 3 | 4 |

64 tube records in total. 30 of them have no published yield strength (`yield_ref: null`).

### Cautions for users of this set

1. **Where the discipline labels come from.** The Columbus maker page labels only stays and one seat tube, through bend names such as "Road bend", "MTB bend" and "29er/32er bend". Every other label comes from a seller: kit names ("Life Road Kit", "Zona Road Tube Set"), catalogue sections (Bicycle Frame Depot's "Mountain Bike Tubes" and "Road/Track/CX Bike Tubes"), series names (Tange "...MTB", "...700C"; Reynolds "All Terrain") or product titles (Velospec "Mtn").
2. **Road and MTB overlap on seat stays.** Columbus sells the same seat-stay sections (Zona 16 x 0.7 and 19 x 0.6) with Road, MTB and Gravel bends, so the road and MTB bands share these tubes.
3. **Many MTB tubes are historical.** These are 1990s 26-inch cross-country sizes (Tange, Reynolds 531 Magnum, new-old-stock Tange Prestige). Current MTB tubes come from Velospec, Bicycle Frame Depot, Columbus (MTB-bend stays and seat tube), a Columbus Life MTB chainstay and Dedacciai Gravel/MTB 29" stays. Filter on `era` if only current tubes should be shown.
4. **Tube type assigned by us.** Bicycle Frame Depot does not say whether a butted main tube is a top or down tube, so we assigned it by size and length. Those rows say so in `tube_type_basis`.
5. **Oval and tapered tubes.** Oval chainstays are recorded with the maker's [major, minor] dimensions, and the round parent OD where the maker states it. Tapered stays are recorded at the large end with `tip_od`. One road head tube (CYRT18250, 56/46) is tapered. The v1 method compares round sections only.
6. **Bicycle Frame Depot butt lengths.** The `butt_raw` values come from a table whose columns the catalogue does not define, and they do not sum to the tube length. Do not use them.
