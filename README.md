# The First Letters spiral-fitting recipe on a CPU-only box: PHerc0358 and PHerc0826, with a PHerc0211 control

This is a walkthrough of one run of villa's published First Letters route on a 4 vCPU / 15 GB Linux machine with no GPU. The route is: spiral fit, export, render, then reader-v3 ink detection. The run covers two never-read scrolls (PHerc0358 and PHerc0826). It also checks the setup against a PHerc0211 segment whose ink map is already published. The walkthrough gives the commands, the time and memory of each stage, the cost, and what came out. It is for anyone who wants to try the First Letters route on a scroll without renting a GPU.

## Headline numbers

| what | result |
|---|---|
| machine | 4 vCPU, 15 GB RAM, no GPU, no swap, Linux x86_64, cmake 3.28.3, uv 0.11.32 |
| code | villa main `ee9198c85fc05b42505f98edf6a9703457fcb5d7` (27 Nov 2026); ink branch `merge-ink-pipelines` `47a9c37f6f8e99afdab47bb46ad425aa726f5dc0`; reader-v3 `aee1d64b` (sha256 `ea405417...984d8a`) |
| builds | spiral-fitting env (CPU torch 2.12.1) 18.5 min; `vc_render_tifxyz` 22.3 min; ink env (CPU torch 2.10.0) about 2 min |
| inputs | band-only fetch of the level-2 Lasagna `nx`/`ny`/`grad_mag` chunks for a 300-slice band: 9,430 chunks per array, 19 min with `curl --parallel` |
| pack | seconds (`pack_resident_pools.py`; a partial download packs fine, as the README says) |
| fit | 5,000 steps in 55 min on PHerc0358 (about 0.55-0.65 s per step steady, 1.08 s while sharing the CPU); peak RSS about 1.7 GB; loss 59.0 to 19.6 |
| export | 11 s: 121 windings, 157 cm2 valid in the band |
| render | seconds per winding (8,000 x 240 px, 17 layers) |
| reader-v3 on CPU | about 0.9 s per 17 x 384 x 384 patch; 72 s per whole-winding window, forward plus reverse layer order |
| main task wall time | 1 h 49 min from a bare box to scored ink maps on 3 windings (3.48 cm2) |
| cost | on-demand rates for this machine class are about $0.17-0.20 per hour (for example AWS m6i.xlarge, $0.192 per hour in us-east-1), so the main task costs under $0.50. The whole session, about 7 h 20 min including every extra band, costs under $1.50 |

## What we ran (in order)

1. **Builds.** Two Python environments made with `uv`: `spiral-fitting/` and `lasagna/` on CPU torch, then `ink-detection/` (koine_machines) with `vesuvius/`. One cmake target, `vc_render_tifxyz`. The apt list is in `scripts/` (commands.txt).
2. **Inputs.** Published files from the open-data bucket:
   - the scroll's Lasagna manifest;
   - its umbilicus;
   - only the level-2 chunk rows that cover the band plus one row each side (base z 7062-7682 for the band z 7222-7522).
   An absent chunk is a 404 and counts as empty. One chunk was truncated by our own download and had to be re-fetched. That is what led to the villa fix "pack_resident_pools names the chunk it cannot decode".
3. **Pack.** `pack_resident_pools.py <manifest> --what normals,grad_mag`.
4. **Fit.** `FIT_SPIRAL_DEVICE=cpu`, with a 400-step probe first (gate: the loss must fall). The main fit then gets as many steps as fit in 90 min (here 5,000). PHerc0358: z_direction_is_top_to_bottom true, left_handed_coordinates false, so the outward sense is ACW. These flags come from the bucket's catalog metadata.json, not from the README example.
5. **Export** of the fitted source surface (tifxyz), then `vc_render_tifxyz` with 17 layers.
6. **reader-v3** with koine_machines inference. It runs on each window in both layer orders, plus a blind control with the same 17 layers shuffled.

## Results

### The setup is right: PHerc0211 control
- We ran our CPU reader-v3 on the public rendered segment `PHerc0211/segments/20261028201525-crop1711-lines123-v9/` (28 x 1720 x 6000).
- It reproduces the published reader-v3 map exactly: pixel correlation 1.000.
- With the layers shuffled (blind control), the map is empty.

### PHerc0358 and PHerc0826: no letters on these bands
- Windows scored:
  - PHerc0358 band z 7222-7522: windings 78 down to 10.
  - PHerc0358 band z 4422-4722: windings 121 down to 95.
  - PHerc0826 band z 8310-8610: windings 78-76.
  - In all, 99 windows (69 + 27 + 3), each in both directions.
- None shows strokes.
- A simple measure separates text from no text: the share of valid pixels where reader-v3 gives P > 0.5.
  - 0211 text: 11.5% forward and 8.1% reverse; the shuffled control gives 0.3-0.8%.
  - Best 0358 window: 5.1%. Most 0358 and 0826 windows: 0-2%.
  - The bright spots on 0358 and 0826 are round blobs where the surface crosses several sheets. They are not strokes.

### Two things a newcomer should know
1. **The default 130-winding model can run past the scroll.** On the PHerc0358 band at z 7222-7522, windings 79-130 lie mostly outside the scroll (under 90% inside). Pick windows from the outermost winding that is at least 90% inside the scroll, not from the last winding index.
2. **A normals-plus-grad_mag fit follows a single sheet only in stretches.** Along some windings the CT shows a clean papyrus fibre grid for about 3,000 px (0358 winding 48). Elsewhere the surface cuts across sheets. Ink detection on such a surface finds blobs, not text. The published First Letters wins used a surface that stays on one sheet. Expect to need that before letters appear.

### What did not work on CPU
- `flatten_spiral_checkpoint --device cpu` still ran its Lasagna stage on CUDA (`Torch not compiled with CUDA enabled`).
- This is fixed by the open villa PR #2697.
- We rendered from the exported source surface instead (export B).

### A scoring lesson
- Before the run, we fixed a "banding" rule: profile power in the text-line band compared with the blind control.
- That rule does not separate the 0211 text window from blind maps (real/blind 1.03).
- Use an absolute high-probability-area test, calibrated on a known-text window, instead.

## Files
- `scripts/`: every script used (fetch, fit config, render, reader, blind control, scoring, previews), `commands.txt` (every command with its minute, including the apt list), `box.txt` (the machine) and `commits.txt` (pinned commits).
- `tables/`: per-window scores, both the pre-registered banding rule and the P > 0.5 share, for every band:
  - `main/`: PHerc0358 band z 7222-7522, windings 74-78, plus the fit loss, gate, manifest, overrides and winding table.
  - `mid_e4/`, `inner_e6/`: the same band, windings 69-71 and 10-68.
  - `band_4422_b2/`, `inner_e6_b2/`: PHerc0358 band z 4422-4722, windings 95-121.
  - `band_0826/`: PHerc0826 band z 8310-8610, windings 76-78.
  - `control_0211/`: the PHerc0211 control against the published reader-v3 map.
- `previews/`: CT middle layer, ink maps (forward, reverse, blind) and overlays for the windows above, the 0211 control, crops, the winding-48 papyrus stretch and the loss curves.
- `logs/`: build, pack, fit, export, render and inference logs with `/usr/bin/time -v` numbers.

Written with AI assistance (Claude). The runs were made on a cloud Linux box with the code pinned above.
