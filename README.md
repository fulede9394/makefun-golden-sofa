# Deny Everything: The Golden Retriever Sofa Cushion Contest

[![make.fun](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/fulede9394/makefun-golden-sofa/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/fulede9394/makefun-golden-sofa/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

An editorial cartoon drawn entirely in code: a golden retriever sits
proudly in the crater of an exploded teal sofa cushion, white stuffing
drifting over the arms, the rug, and the dog itself — including a hat of
fluff and a scrap of cushion fabric draped over one ear. Half-lidded
eyes slide sideways, brows raised, mouth a flat line. Nothing happened.

## Approach

- `main.py` is pure Python standard library — no PIL, nothing to install.
- A small span-filling rasterizer (ellipses, rounded rects, polygons,
  capsule lines, arcs) draws the scene at 2x resolution, then box
  downsamples to 1024x1024 for anti-aliased edges.
- Stuffing is built from shaded multi-lobe blobs placed deterministically
  (seeded RNG), so every run produces byte-identical output.
- The PNG is encoded by hand with `zlib` + `struct` and written to
  `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`).

## Run

```sh
python3 main.py
```
