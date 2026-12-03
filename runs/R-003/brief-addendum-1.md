# R-003 Brief addendum 1 — 2026-12-02 21:25 ET (sent to running agent)

Owner answers relayed by the CTO:
1. **Q-01 Geometry:** rider is 5 ft 8 in (173 cm); any endurance gravel geometry is acceptable. Pick a published endurance/all-road gravel frame in the size a 173 cm rider would ride (typically ~54 cm / M), cite it, and mark it as the build's working geometry (status: literature, owner-accepted). File stays `builds/gravel-01/requirements/placeholder-geometry.yaml`.
2. **Q-05:** No bikepacking or luggage loads. 74.8 kg rider, typical gravel (fire roads and rough unpaved roads).
3. **Standards:** owner has no preference and delegates the choice. The recommendation in `library/standards/README.md` is the decision proposal; write the reasoning so a non-engineer can approve it, and state the conservative sensitivity case.
4. **Context:** stiffness targets will come from metal tubes sold by frame builders (owner's approach). Load cases remain necessary for strength, fatigue and buckling checks, which stiffness-matching does not cover. No other scope change.
