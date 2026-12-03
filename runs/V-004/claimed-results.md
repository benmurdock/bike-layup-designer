# Claimed results from R-003 rework-1 (extracted verbatim by the CTO from Appendix A of builds/gravel-01/requirements/loads-method.md at commit fb7e6e1)


### Geometry consistency checks (calcs/frame/geometry.py::geometry_checks)

- fork_offset_from_points: 47.0 mm
- trail: 65.9 mm
- front_center_model: 615.0 mm
- front_center_published: 617.4 mm
- front_axle_height_above_bb: 103.1 mm
- axle_to_crown_along_axis: 383.0 mm
- wheelbase: 1034.6 mm
- effective_top_tube: 575.4 mm
- bb_height: 275.0 mm

### Source comparisons (difference of first relative to second)

| record A | A | record B | B | (A-B)/B | > 20 %? |
|---|---|---|---|---|---|
| LC-ASTM-C2-HFAT-FTEN | 800 | LC-ISO-RACE-HFAT-FFWD | 600 | +33.3% | YES |
| LC-ASTM-C2-HFAT-FCOMP | 600 | LC-ISO-RACE-HFAT-FRWD | 600 | +0.0% | no |
| LC-ASTM-C2-HFAT-N | 50000 | LC-ISO-RACE-HFAT-N | 100000 | -50.0% | YES |
| LC-ASTM-C2-VFAT-FMAX | 1200 | LC-ISO-RACE-VFAT-F | 1200 | +0.0% | no |
| LC-ASTM-C2-VFAT-N | 50000 | LC-ISO-RACE-VFAT-N | 50000 | +0.0% | no |
| LC-ISO-RACE-FMASS-DROP | 212 | LC-ASTM-C2-FMASS-DROP | 180 | +17.8% | no |
| LC-TBIS-RACE-PEDAL-S2-F | 1200 | LC-ISO-RACE-PEDAL-F | 1100 | +9.1% | no |
| LC-TBIS-RACE-HFAT-S2-F | 650 | LC-ISO-RACE-HFAT-FFWD | 600 | +8.3% | no |
| LC-TBIS-RACE-VFAT-S2-F | 1300 | LC-ISO-RACE-VFAT-F | 1200 | +8.3% | no |
| LC-ISO-MTB-FMASS-DROP | 360 | LC-ISO-RACE-FMASS-DROP | 212 | +69.8% | YES |
| LC-ISO-MTB-HFAT-FFWD | 1200 | LC-ISO-RACE-HFAT-FFWD | 600 | +100.0% | YES |
| LC-ISO-MTB-PEDAL-F | 1200 | LC-ISO-RACE-PEDAL-F | 1100 | +9.1% | no |

### Design basis (most demanding public value per test, rule D-014)

| quantity | value | governing record | candidates |
|---|---|---|---|
| impact_energy_Nmm | 92300 | LC-TBIS-MTB-FMASS-S2-E | LC-ISO-RACE-FMASS-MASS x g x LC-ISO-RACE-FMASS-DROP, LC-ISO-RACE-FMASS-MASS x g x LC-ISO-MTB-FMASS-DROP, LC-ISO-RACE-FMASS-MASS x g x LC-ASTM-C2-FMASS-DROP, LC-ISO-RACE-FMASS-MASS x g x LC-ASTM-C3-FMASS-DROP, LC-TBIS-RACE-FMASS-S2-E, LC-TBIS-MTB-FMASS-S2-E |
| pedal_force | 1300 | LC-TBIS-MTB-PEDAL-S2-F | LC-ISO-RACE-PEDAL-F, LC-ISO-MTB-PEDAL-F, LC-TBIS-RACE-PEDAL-S1-F, LC-TBIS-RACE-PEDAL-S2-F, LC-TBIS-MTB-PEDAL-S2-F |
| pedal_cycles | 120000 | LC-TBIS-RACE-PEDAL-S1-N | LC-ISO-RACE-PEDAL-N, LC-TBIS-RACE-PEDAL-S1-N, LC-TBIS-RACE-PEDAL-S2-N, LC-TBIS-MTB-PEDAL-S2-N |
| hfat_forward | 1250 | LC-TBIS-MTB-HFAT-S2-FFWD | LC-ISO-RACE-HFAT-FFWD, LC-ISO-MTB-HFAT-FFWD, LC-ASTM-C2-HFAT-FTEN, LC-ASTM-C3-HFAT-FTEN, LC-TBIS-RACE-HFAT-S2-F, LC-TBIS-MTB-HFAT-S2-FFWD |
| hfat_rearward | 650 | LC-TBIS-RACE-HFAT-S2-F | LC-ISO-RACE-HFAT-FRWD, LC-ISO-MTB-HFAT-FRWD, LC-ASTM-C2-HFAT-FCOMP, LC-ASTM-C3-HFAT-FCOMP, LC-TBIS-RACE-HFAT-S2-F, LC-TBIS-MTB-HFAT-S2-FRWD |
| hfat_cycles | 120000 | LC-TBIS-RACE-HFAT-S1-N | LC-ISO-RACE-HFAT-N, LC-ISO-MTB-HFAT-N, LC-ASTM-C2-HFAT-N, LC-ASTM-C3-HFAT-N, LC-TBIS-RACE-HFAT-S1-N, LC-TBIS-RACE-HFAT-S2-N |
| vfat_force | 1300 | LC-TBIS-RACE-VFAT-S2-F | LC-ISO-RACE-VFAT-F, LC-ISO-MTB-VFAT-F, LC-ASTM-C2-VFAT-FMAX, LC-ASTM-C3-VFAT-FMAX, LC-TBIS-RACE-VFAT-S2-F, LC-TBIS-MTB-VFAT-S2-F |
| vfat_cycles | 60000 | LC-TBIS-RACE-VFAT-S1-N | LC-ISO-RACE-VFAT-N, LC-ASTM-C2-VFAT-N, LC-TBIS-RACE-VFAT-S1-N, LC-TBIS-RACE-VFAT-S2-N |
| fmass_drop | 360 | LC-ISO-MTB-FMASS-DROP | LC-ISO-RACE-FMASS-DROP, LC-ISO-MTB-FMASS-DROP, LC-ASTM-C2-FMASS-DROP, LC-ASTM-C3-FMASS-DROP |
| fframe_drop | 300 | LC-ISO-MTB-FFRAME-DROP | LC-ISO-RACE-FFRAME-DROP, LC-ISO-MTB-FFRAME-DROP, LC-ASTM-C3-FFRAME-DROP |
| fframe_m3 | 68000 | LC-TBIS-RACE-FFRAME-S2-M3 | LC-ISO-RACE-FFRAME-M3, LC-TBIS-RACE-FFRAME-S2-M3 |
| fork_static | 1500 | LC-ISO-MTB-FORK-STATIC | LC-ISO-RACE-FORK-STATIC, LC-ISO-MTB-FORK-STATIC |
| fork_fatigue | 700 | LC-TBIS-MTB-FORK-FAT-S2 | LC-ISO-RACE-FORK-FAT, LC-ISO-MTB-FORK-FAT, LC-TBIS-MTB-FORK-FAT-S2 |
| rear_triangle_force | 3700 | LC-TBIS-REAR-TRI-FAT-F | LC-TBIS-REAR-TRI-FAT-F |
| rear_triangle_cycles | 100000 | LC-TBIS-REAR-TRI-FAT-N | LC-TBIS-REAR-TRI-FAT-N |
| pedal_overload | 2500 | LC-EFBE-GRAVITY-PEDAL-MAX | LC-EFBE-GRAVITY-PEDAL-MAX |
| brake_mount_rearward | 500 | LC-ISO-MTB-BRAKEMOUNT-FRWD | LC-ISO-RACE-BRAKEMOUNT-FRWD, LC-ISO-MTB-BRAKEMOUNT-FRWD |
| brake_mount_forward | 200 | LC-ISO-MTB-BRAKEMOUNT-FFWD | LC-ISO-RACE-BRAKEMOUNT-FFWD, LC-ISO-MTB-BRAKEMOUNT-FFWD |

### Riding-case magnitudes (scaled up only; D-014 max)

- sprint_pedal_force_from_force_study: 1100.0
- sprint_pedal_force_from_torque_study: 1568.3
- sprint_pedal_force_used: 1568.3
- front_impact: 1900.0
- rear_impact: 4000.0
- brake_decel: 7.0
- rider_weight_N: 733.5
- chainring_radius: 60.7
- cog_radius: 22.5

### Tube load envelopes (N, N·mm) — 13 stiffness variants each

N+ = max tension, N- = max compression, |T| = max torque, M = max resultant bending moment.


**DB-PEDAL (fatigue peak)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 205 | 101594 | 139717 | L/in/link|DTx0.5 |
| TT | 0 | 796 | 65660 | 115139 | L/in/pinned|DTx0.5 |
| DT | 1107 | 0 | 143745 | 253816 | L/in/link|TTx0.5 |
| ST | 879 | 0 | 53412 | 141406 | R/in/pinned|DTx0.5 |
| SS | 0 | 1013 | 2213 | 22501 | L/in/link|SSx2 |
| CS | 342 | 2025 | 22590 | 43810 | R/in/pinned|DTx0.5 |

**DB-PEDAL-OVERLOAD (static)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 417 | 195372 | 275082 | 26deg/L/in/link|DTx0.5 |
| TT | 0 | 1624 | 126269 | 221422 | 45deg/L/in/pinned|DTx0.5 |
| DT | 2257 | 0 | 276433 | 488107 | 45deg/L/in/link|TTx0.5 |
| ST | 1792 | 0 | 102715 | 271934 | 45deg/R/in/pinned|DTx0.5 |
| SS | 0 | 2031 | 4517 | 44580 | 26deg/L/in/link|SSx2 |
| CS | 658 | 4856 | 43997 | 90911 | 26deg/R/in/pinned|DTx0.5 |

**DB-REAR-TRI (fatigue peak)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 408 | 0 | 224959 | down|DTx0.5 |
| TT | 0 | 1772 | 0 | 8945 | down|HTx0.5 |
| DT | 2464 | 0 | 0 | 45320 | down|HTx0.5 |
| ST | 1893 | 0 | 0 | 8897 | down|STx2 |
| SS | 0 | 1162 | 24 | 556 | down|HTx0.5 |
| CS | 616 | 0 | 36 | 1108 | down|HTx0.5 |

**DB-HFAT (fatigue peak)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 495 | 257 | 0 | 222767 | forward|DTx0.5 |
| TT | 63 | 121 | 0 | 197883 | forward|DTx0.5 |
| DT | 1302 | 677 | 0 | 340331 | forward|DTx2 |
| ST | 334 | 643 | 0 | 108982 | forward|STx2 |
| SS | 109 | 57 | 315 | 4370 | forward|DTx0.5 |
| CS | 593 | 308 | 886 | 26925 | forward|CSx2 |

**DB-VFAT (fatigue peak)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 146 | 0 | 0 | 63753 | down|STx0.5 |
| TT | 0 | 278 | 0 | 96770 | down|TTx2 |
| DT | 460 | 0 | 0 | 36925 | down|STx0.5 |
| ST | 0 | 555 | 0 | 122450 | down|STx2 |
| SS | 0 | 623 | 561 | 16400 | down|SSx2 |
| CS | 312 | 0 | 80 | 6358 | down|TTx0.5 |

**DB-FMASS (impact screening)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 1736 | 0 | 745902 | energy-equivalent|TTx2 |
| TT | 269 | 104 | 0 | 704697 | energy-equivalent|TTx2 |
| DT | 0 | 4351 | 0 | 1433414 | energy-equivalent|DTx2 |
| ST | 2367 | 0 | 0 | 408891 | energy-equivalent|STx2 |
| SS | 0 | 542 | 1748 | 28671 | energy-equivalent|SSx2 |
| CS | 0 | 2354 | 4196 | 75804 | energy-equivalent|CSx2 |

**DB-IMPACT-ENERGY (impact screening, governing)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 1871 | 0 | 804044 | design-basis-energy|TTx2 |
| TT | 290 | 112 | 0 | 759627 | design-basis-energy|TTx2 |
| DT | 0 | 4690 | 0 | 1545146 | design-basis-energy|DTx2 |
| ST | 2552 | 0 | 0 | 440763 | design-basis-energy|STx2 |
| SS | 0 | 584 | 1885 | 30906 | design-basis-energy|SSx2 |
| CS | 0 | 2537 | 4523 | 81712 | design-basis-energy|CSx2 |

**DB-FORK-REACTION (fatigue peak)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 263 | 263 | 0 | 118508 | forward|DTx0.5 |
| TT | 64 | 64 | 0 | 105270 | forward|DTx0.5 |
| DT | 693 | 693 | 0 | 181051 | forward|DTx2 |
| ST | 342 | 342 | 0 | 57977 | forward|STx2 |
| SS | 58 | 58 | 168 | 2325 | forward|DTx0.5 |
| CS | 316 | 316 | 471 | 14324 | forward|CSx2 |

**R-SPRINT (static)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 551 | 0 | 82933 | 170688 | R|DTx2 |
| TT | 0 | 955 | 41566 | 44401 | L|DTx0.5 |
| DT | 1422 | 0 | 101068 | 135467 | R|TTx0.5 |
| ST | 1070 | 0 | 40973 | 142875 | L|STx2 |
| SS | 0 | 1065 | 3487 | 21082 | L|SSx2 |
| CS | 0 | 3598 | 25125 | 67299 | R|CSx2 |

**R-SADDLE (static)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 34 | 0 | 61891 | down|STx0.5 |
| TT | 0 | 407 | 0 | 40833 | down|TTx2 |
| DT | 594 | 0 | 0 | 14622 | down|DTx2 |
| ST | 0 | 595 | 0 | 51550 | down|STx2 |
| SS | 0 | 638 | 241 | 7124 | down|SSx2 |
| CS | 330 | 0 | 29 | 2792 | down|CSx2 |

**R-BAR-CURB (static)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 666 | 0 | 79756 | down|DTx0.5 |
| TT | 0 | 113 | 0 | 23315 | down|DTx0.5 |
| DT | 65 | 0 | 0 | 53005 | down|DTx2 |
| ST | 66 | 0 | 0 | 15691 | down|STx2 |
| SS | 0 | 55 | 35 | 481 | down|DTx0.5 |
| CS | 27 | 0 | 133 | 4119 | down|CSx2 |

**R-FORK-CURB (static)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 791 | 0 | 356427 | rearward|DTx0.5 |
| TT | 193 | 0 | 0 | 316612 | rearward|DTx0.5 |
| DT | 0 | 2083 | 0 | 544529 | rearward|DTx2 |
| ST | 1029 | 0 | 0 | 174371 | rearward|STx2 |
| SS | 0 | 175 | 504 | 6992 | rearward|DTx0.5 |
| CS | 0 | 949 | 1418 | 43081 | rearward|CSx2 |

**R-FRONT-IMPACT (static)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 1553 | 0 | 245121 | standing_bar30|DTx0.5 |
| TT | 0 | 1316 | 0 | 52115 | standing_bar50|DTx0.5 |
| DT | 1694 | 0 | 0 | 127727 | standing_bar50|DTx2 |
| ST | 1323 | 0 | 0 | 36405 | standing_bar50|STx2 |
| SS | 0 | 834 | 66 | 1002 | standing_bar50|DTx0.5 |
| CS | 440 | 0 | 293 | 8994 | standing_bar50|CSx2 |

**R-REAR-IMPACT (static)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 2303 | 0 | 441331 | seated_bar|DTx0.5 |
| TT | 0 | 2019 | 0 | 130304 | seated_bar|TTx2 |
| DT | 2847 | 0 | 0 | 169553 | seated_bar|DTx2 |
| ST | 0 | 600 | 0 | 116083 | seated|STx2 |
| SS | 0 | 2190 | 556 | 16754 | seated_bar|SSx2 |
| CS | 1130 | 0 | 504 | 20101 | seated_bar|CSx2 |

**R-BRAKE (static)**

| tube | N+ (N) | N- (N) | abs T (N·mm) | M (N·mm) | M driver |
|---|---|---|---|---|---|
| HT | 0 | 918 | 0 | 145383 | bar0.3|DTx0.5 |
| TT | 314 | 0 | 0 | 154661 | bar0.3|DTx0.5 |
| DT | 0 | 326 | 0 | 258625 | bar0.3|DTx2 |
| ST | 471 | 0 | 0 | 83799 | bar0.3|STx2 |
| SS | 101 | 65 | 251 | 3555 | bar0.3|DTx0.5 |
| CS | 37 | 49 | 678 | 20509 | bar0.3|CSx2 |

### Fatigue ranges (max difference between any two states of the cycle, incl. unloaded)


**DB-PEDAL (fatigue peak) — ranges**

| tube | N range (N) | T range (N·mm) | M range (N·mm) |
|---|---|---|---|
| HT | 205 | 189751 | 205146 |
| TT | 796 | 130228 | 216379 |
| DT | 1107 | 278053 | 505993 |
| ST | 879 | 100730 | 274040 |
| SS | 1013 | 3290 | 34299 |
| CS | 2025 | 38417 | 51337 |

**DB-REAR-TRI (fatigue peak) — ranges**

| tube | N range (N) | T range (N·mm) | M range (N·mm) |
|---|---|---|---|
| HT | 408 | 0 | 224959 |
| TT | 1772 | 0 | 8945 |
| DT | 2464 | 0 | 45320 |
| ST | 1893 | 0 | 8897 |
| SS | 1162 | 24 | 556 |
| CS | 616 | 36 | 1108 |

**DB-HFAT (fatigue peak) — ranges**

| tube | N range (N) | T range (N·mm) | M range (N·mm) |
|---|---|---|---|
| HT | 752 | 0 | 338606 |
| TT | 184 | 0 | 300782 |
| DT | 1979 | 0 | 517303 |
| ST | 977 | 0 | 165653 |
| SS | 166 | 479 | 6643 |
| CS | 902 | 1347 | 40927 |

**DB-VFAT (fatigue peak) — ranges**

| tube | N range (N) | T range (N·mm) | M range (N·mm) |
|---|---|---|---|
| HT | 146 | 0 | 63753 |
| TT | 278 | 0 | 96770 |
| DT | 460 | 0 | 36925 |
| ST | 555 | 0 | 122450 |
| SS | 623 | 561 | 16400 |
| CS | 312 | 80 | 6358 |

**DB-FORK-REACTION (fatigue peak) — ranges**

| tube | N range (N) | T range (N·mm) | M range (N·mm) |
|---|---|---|---|
| HT | 526 | 0 | 237017 |
| TT | 129 | 0 | 210541 |
| DT | 1385 | 0 | 362101 |
| ST | 684 | 0 | 115953 |
| SS | 116 | 335 | 4650 |
| CS | 631 | 943 | 28648 |

### Sub-case information and baseline support reactions (N)

- DB-PEDAL (fatigue peak) [L/out/link]: tie_rod_tension=2126.5 reactions={'FA': [0.0, -169.7, 687.7], 'RA': [0.0, 0.0, 601.2]}
- DB-PEDAL (fatigue peak) [L/in/link]: tie_rod_tension=2126.5 reactions={'FA': [0.0, 169.7, 687.7], 'RA': [0.0, 0.0, 601.2]}
- DB-PEDAL (fatigue peak) [R/out/link]: tie_rod_tension=2126.5 reactions={'FA': [0.0, 169.7, 687.7], 'RA': [0.0, 0.0, 601.2]}
- DB-PEDAL (fatigue peak) [R/in/link]: tie_rod_tension=2126.5 reactions={'FA': [-0.0, -169.7, 687.7], 'RA': [-0.0, 0.0, 601.2]}
- DB-PEDAL (fatigue peak) [L/out/pinned]: tie_rod_tension=2126.5 reactions={'FA': [-67.0, -214.5, 686.0], 'RA': [67.0, 44.8, 602.9]}
- DB-PEDAL (fatigue peak) [L/in/pinned]: tie_rod_tension=2126.5 reactions={'FA': [-67.0, 21.5, 686.0], 'RA': [67.0, 148.2, 602.9]}
- DB-PEDAL (fatigue peak) [R/out/pinned]: tie_rod_tension=2126.5 reactions={'FA': [-67.0, 170.1, 686.0], 'RA': [67.0, -0.4, 602.9]}
- DB-PEDAL (fatigue peak) [R/in/pinned]: tie_rod_tension=2126.5 reactions={'FA': [-67.0, -65.9, 686.0], 'RA': [67.0, -103.8, 602.9]}
- DB-PEDAL-OVERLOAD (static) [26deg/L/out/link]: tie_rod_tension=5198.1 reactions={'FA': [0.0, -326.3, 1402.9], 'RA': [-0.0, 0.0, 1075.7]}
- DB-PEDAL-OVERLOAD (static) [26deg/L/in/link]: tie_rod_tension=5198.1 reactions={'FA': [0.0, 326.3, 1402.9], 'RA': [-0.0, 0.0, 1075.7]}
- DB-PEDAL-OVERLOAD (static) [26deg/R/out/link]: tie_rod_tension=5198.1 reactions={'FA': [0.0, 326.3, 1402.9], 'RA': [-0.0, 0.0, 1075.7]}
- DB-PEDAL-OVERLOAD (static) [26deg/R/in/link]: tie_rod_tension=5198.1 reactions={'FA': [-0.0, -326.3, 1402.9], 'RA': [0.0, 0.0, 1075.7]}
- DB-PEDAL-OVERLOAD (static) [26deg/L/out/pinned]: tie_rod_tension=5198.1 reactions={'FA': [-132.3, -442.8, 1399.4], 'RA': [132.3, 116.5, 1079.2]}
- DB-PEDAL-OVERLOAD (static) [26deg/L/in/pinned]: tie_rod_tension=5198.1 reactions={'FA': [-132.3, 48.5, 1399.4], 'RA': [132.3, 277.8, 1079.2]}
- DB-PEDAL-OVERLOAD (static) [26deg/R/out/pinned]: tie_rod_tension=5198.1 reactions={'FA': [-132.3, 334.3, 1399.4], 'RA': [132.3, -8.0, 1079.2]}
- DB-PEDAL-OVERLOAD (static) [26deg/R/in/pinned]: tie_rod_tension=5198.1 reactions={'FA': [-132.3, -157.0, 1399.4], 'RA': [132.3, -169.3, 1079.2]}
- DB-PEDAL-OVERLOAD (static) [45deg/L/out/link]: tie_rod_tension=4089.5 reactions={'FA': [-0.0, -326.3, 1322.5], 'RA': [0.0, 0.0, 1156.1]}
- DB-PEDAL-OVERLOAD (static) [45deg/L/in/link]: tie_rod_tension=4089.5 reactions={'FA': [0.0, 326.3, 1322.5], 'RA': [-0.0, -0.0, 1156.1]}
- DB-PEDAL-OVERLOAD (static) [45deg/R/out/link]: tie_rod_tension=4089.5 reactions={'FA': [0.0, 326.3, 1322.5], 'RA': [-0.0, 0.0, 1156.1]}
- DB-PEDAL-OVERLOAD (static) [45deg/R/in/link]: tie_rod_tension=4089.5 reactions={'FA': [-0.0, -326.3, 1322.5], 'RA': [0.0, 0.0, 1156.1]}
- DB-PEDAL-OVERLOAD (static) [45deg/L/out/pinned]: tie_rod_tension=4089.5 reactions={'FA': [-128.8, -412.5, 1319.2], 'RA': [128.8, 86.2, 1159.5]}
- DB-PEDAL-OVERLOAD (static) [45deg/L/in/pinned]: tie_rod_tension=4089.5 reactions={'FA': [-128.8, 41.4, 1319.2], 'RA': [128.8, 284.9, 1159.5]}
- DB-PEDAL-OVERLOAD (static) [45deg/R/out/pinned]: tie_rod_tension=4089.5 reactions={'FA': [-128.8, 327.2, 1319.2], 'RA': [128.8, -0.8, 1159.5]}
- DB-PEDAL-OVERLOAD (static) [45deg/R/in/pinned]: tie_rod_tension=4089.5 reactions={'FA': [-128.8, -126.7, 1319.2], 'RA': [128.8, -199.6, 1159.5]}
- DB-REAR-TRI (fatigue peak) [down]:  reactions={'RA': [0.0, -0.0, 2168.3], 'FA': [0.0, -0.0, 1531.7]}
- DB-HFAT (fatigue peak) [forward]:  reactions={'RA': [-1250.0, -0.0, -32.7], 'FA': [0.0, 0.0, 32.7]}
- DB-HFAT (fatigue peak) [rearward]:  reactions={'RA': [650.0, 0.0, 17.0], 'FA': [-0.0, 0.0, -17.0]}
- DB-VFAT (fatigue peak) [down]:  reactions={'RA': [-0.0, 0.0, 1136.7], 'FA': [-0.0, -0.0, 163.3]}
- DB-FMASS (impact screening) [energy-equivalent]: energy_Nmm=79433.9, stiffness=114.6, force=4266.3 reactions={'RA': [4266.3, 0.0, -0.0]}
- DB-IMPACT-ENERGY (impact screening, governing) [design-basis-energy]: energy_Nmm=92300.0, stiffness=114.6, force=4598.8 reactions={'RA': [4598.8, 0.0, -0.0]}
- DB-FORK-REACTION (fatigue peak) [forward]:  reactions={'RA': [-665.0, -0.0, -17.4], 'FA': [0.0, -0.0, -201.2]}
- DB-FORK-REACTION (fatigue peak) [rearward]:  reactions={'RA': [665.0, 0.0, 17.4], 'FA': [-0.0, 0.0, 201.2]}
- R-SPRINT (static) [L]: chain_tension=4276.2, bar_pull=834.8 reactions={'RA': [-0.0, 0.0, 570.0], 'FA': [-0.0, 0.0, 163.6]}
- R-SPRINT (static) [R]: chain_tension=4276.2, bar_pull=834.8 reactions={'RA': [-0.0, 0.0, 570.0], 'FA': [-0.0, 0.0, 163.6]}
- R-SADDLE (static) [down]:  reactions={'RA': [0.0, 0.0, 1180.7], 'FA': [0.0, 0.0, 319.3]}
- R-BAR-CURB (static) [down]:  reactions={'RA': [0.0, -0.0, 83.0], 'FA': [0.0, 0.0, 617.0]}
- R-FORK-CURB (static) [rearward]:  reactions={'RA': [2000.0, 0.0, 52.4], 'FA': [-0.0, -0.0, -52.4]}
- R-FRONT-IMPACT (static) [standing_bar30]: rider_total=-3428.3, other_wheel=1528.3, physical=1.0 reactions={'RA': [0.0, -0.0, -0.0], 'FA': [0.0, -0.0, -0.0]}
- R-FRONT-IMPACT (static) [standing_bar50]: rider_total=-2933.5, other_wheel=1033.5, physical=1.0 reactions={'RA': [0.0, -0.0, -0.0], 'FA': [0.0, 0.0, -0.0]}
- R-FRONT-IMPACT (static) [seated]: rider_total=-6478.2, other_wheel=4578.2, physical=0.0 reactions={'RA': [0.0, -0.0, -0.0], 'FA': [0.0, -0.0, -0.0]}
- R-FRONT-IMPACT (static) [seated_bar]: rider_total=-4188.3, other_wheel=2288.3, physical=0.0 reactions={'RA': [0.0, -0.0, -0.0], 'FA': [0.0, 0.0, -0.0]}
- R-REAR-IMPACT (static) [standing_bar30]: rider_total=-8972.8, other_wheel=4972.8, physical=0.0 reactions={'RA': [0.0, -0.0, -0.0], 'FA': [0.0, 0.0, -0.0]}
- R-REAR-IMPACT (static) [standing_bar50]: rider_total=-11353.9, other_wheel=7353.9, physical=0.0 reactions={'RA': [-0.0, -0.0, -0.0], 'FA': [0.0, 0.0, -0.0]}
- R-REAR-IMPACT (static) [seated]: rider_total=-5660.1, other_wheel=1660.1, physical=1.0 reactions={'RA': [0.0, -0.0, -0.0], 'FA': [0.0, -0.0, -0.0]}
- R-REAR-IMPACT (static) [seated_bar]: rider_total=-7321.2, other_wheel=3321.2, physical=1.0 reactions={'RA': [0.0, -0.0, -0.0], 'FA': [0.0, -0.0, -0.0]}
- R-BRAKE (static) [bar0.3]: braking_force=607.6, normal_force=851.2 reactions={'FA': [-0.0, -0.0, -159.4], 'RA': [0.0, 0.0, 159.4]}
- R-BRAKE (static) [bar0.5]: braking_force=607.6, normal_force=851.2 reactions={'FA': [-0.0, -0.0, -30.1], 'RA': [-0.0, 0.0, 30.1]}
- R-BRAKE (static) [bar0.7]: braking_force=607.6, normal_force=851.2 reactions={'FA': [-0.0, -0.0, 99.2], 'RA': [0.0, -0.0, -99.2]}
