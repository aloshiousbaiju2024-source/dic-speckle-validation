# DIC speckle validation

Tools and notes from validating a 2D Digital Image Correlation (DIC) pipeline
(iCorrVision-2D) on **synthetic speckle images with a known displacement**.

## Idea

Real DIC data has no ground truth. Here a MATLAB script generates a synthetic
speckle pattern and shifts it by a known displacement (u = 2 px, v = 1 px per
step). Any deviation in the correlation output is therefore an error of the
pipeline or its settings, not of the specimen.

## Contents

| File | Purpose |
|---|---|
| `matlab/speckle_generator.m` | Generates 512x512 speckle images (3000 speckles, radius 2-5 px, Gaussian blur, noise) with a known translation per frame. Seeded (`rng(42)`) for reproducibility. |
| `python/speckle_analysis.py` | Detects speckles and computes nearest-neighbour spacing and empty-window statistics to judge subset size. |
| `python/fix_positions.py` | Post-processing: adds the ROI offset to the exported `xm*/ym*` position arrays so the grid is plotted at the correct image location. |

## Results

Distribution of the measured u-displacement at instant 3 with reference subset
size 60. The true value is 4.0 mm; 92.1 % of the valid points hit it exactly.

![Histogram of u-displacement, RSS 60](images/histogram_u_displacement.svg)

## Findings

- Reference subset size 60 / search subset size 90 removed displacement
  "pixel-locking" (about 92 % of values exactly on the true shift).
- RSS 90 / SSS 120 gave 100 % exact values but a higher share of failed
  matches (NaN, 50-75 %).
- The NaN rate grows with displacement magnitude.
- Mean speckle spacing is about 14 px, far below the 60 px subset, and only
  0.4 % of 60x60 windows were empty, so "too little pattern in the subset" is
  **not** the cause of the gaps.
- Open: a gap rate of roughly 30 % remains. Untested ideas: incremental
  (Eulerian) configuration, larger search subset, lower correlation
  threshold, larger ROI.

## Usage

```bash
# 1. Generate images in MATLAB: run matlab/speckle_generator.m
# 2. Analyse spacing
pip install opencv-python scipy numpy
python python/speckle_analysis.py Image_0000.png 60 20 50
# 3. Fix grid positions after correlation
python python/fix_positions.py "<roi_config>" "<results_folder>" "<output_folder>" [valmm] [valpixel]
```

## Note on third-party code

The correlation itself is done with iCorrVision-2D (separate project, own
licence). It is not included here; only my own scripts are.
