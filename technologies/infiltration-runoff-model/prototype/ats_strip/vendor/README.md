# Vendored from ATS

Source: the ATS source tree in the image `metsi/ats:ats-1.6-latest`, commit `631ab842ff8cc5d2853a70dc4f3550bf5d0b0aa5`.
The four files are unchanged copies. ATS has a three-clause BSD license: `LICENSE_ATS`, with the notices in `COPYRIGHT_ATS`.

| File here | Path in the ATS repository | sha256 |
|---|---|---|
| `LICENSE_ATS` | `LICENSE` | `efce298035a8cd6eb9b71cb9dcf9d4b7ebc9b9498741f8420b089efc9644a208` |
| `COPYRIGHT_ATS` | `COPYRIGHT` | `02fd6e607c242011f026ffcb0059fd94d68d5207fc768ed8942217c6623f1f03` |
| `meshing_ats.py` | `tools/meshing/meshing_ats/meshing_ats.py` | `16f29e6b67bbe29a386bd78b27239e428ad2a80efaa1a3767e78f7906a9578b7` |
| `ref_hillslope_inf.xml` | `testing/ats-regression-tests/04_integrated_hydro/hillslope_inf.xml` | `e563c1062e1d25600fec13136d748713d10bec427a21b55cb9f09391a0e00f52` |

`make_case.py` uses `meshing_ats.py` to write the mesh. `ats_xml.py` starts from `ref_hillslope_inf.xml`.
