"""
fix_positions.py

Corrects the position of iCorrVision-2D Correlation results.

WHY: Correlation's matching algorithm works correctly using LOCAL (crop-relative)
coordinates, but a separate bug causes the SAVED xm/ym coordinate files (used only
for plotting position in PostProcessing) to be recorded relative to the wrong
origin, making results always appear shifted toward one corner of the image.

WHAT THIS DOES: Reads the ROI's TRUE saved position from your .dat config file
(the one you save when clicking "ROI" in Correlation), then adds that correct
offset to every xm/ym coordinate file in your results folder, saving the
corrected versions to a new output folder. It does NOT touch or re-run any
correlation/matching computation — only the coordinate bookkeeping used for
plotting.

HOW TO USE:
    python fix_positions.py "C:\path\to\your_roi_config_file.dat" "C:\Results_Correlation" "C:\Results_Correlation_Fixed"

Then point PostProcessing's "Results folder" at the new corrected folder.
"""

import sys
import os
import glob
import numpy as np


def parse_roi_config(config_path):
    """Extract the ROI's true xinitline, yinitline (position before the subset
    selection overwrites them) from the saved .dat config file."""
    with open(config_path, "r") as f:
        lines = [line.rstrip("\n") for line in f]

    xinitline_roi = None
    yinitline_roi = None

    for idx, line in enumerate(lines):
        if line.strip() == "ROI:":
            xinitline_roi = float(lines[idx + 1])
            yinitline_roi = float(lines[idx + 2])
            break

    if xinitline_roi is None:
        raise ValueError(
            "Could not find a 'ROI:' section in the config file. "
            "Make sure you selected the correct .dat file saved when you "
            "clicked the ROI button in Correlation."
        )

    return xinitline_roi, yinitline_roi


def fix_results(config_path, results_folder, output_folder, valmm=1.0, valpixel=1.0):
    xinitline_roi, yinitline_roi = parse_roi_config(config_path)
    cal = valmm / valpixel

    x_offset = xinitline_roi * cal
    y_offset = yinitline_roi * cal

    print(f"True ROI position found in config: x={xinitline_roi}, y={yinitline_roi}")
    print(f"Applying offset: x_offset={x_offset}, y_offset={y_offset}")

    os.makedirs(output_folder, exist_ok=True)

    xm_files = sorted(glob.glob(os.path.join(results_folder, "xm*.dat")))
    ym_files = sorted(glob.glob(os.path.join(results_folder, "ym*.dat")))

    if not xm_files:
        raise ValueError(f"No xm*.dat files found in {results_folder}")

    for xm_path in xm_files:
        data = np.genfromtxt(xm_path)
        corrected = data + x_offset
        out_path = os.path.join(output_folder, os.path.basename(xm_path))
        np.savetxt(out_path, corrected, fmt="%.10e")
        print(f"Corrected {os.path.basename(xm_path)} -> {out_path}")

    for ym_path in ym_files:
        data = np.genfromtxt(ym_path)
        corrected = data + y_offset
        out_path = os.path.join(output_folder, os.path.basename(ym_path))
        np.savetxt(out_path, corrected, fmt="%.10e")
        print(f"Corrected {os.path.basename(ym_path)} -> {out_path}")

    # Copy every other result file (um*, vm*, etc.) unchanged, since only
    # position (xm/ym) was ever wrong - the displacement values themselves
    # are already correct.
    other_files = [
        f for f in glob.glob(os.path.join(results_folder, "*.dat"))
        if not (os.path.basename(f).startswith("xm") or os.path.basename(f).startswith("ym"))
    ]
    for f in other_files:
        data = np.genfromtxt(f)
        out_path = os.path.join(output_folder, os.path.basename(f))
        np.savetxt(out_path, data, fmt="%.10e")
        print(f"Copied (unchanged) {os.path.basename(f)} -> {out_path}")

    print("\nDone. Point PostProcessing's 'Results folder' at:")
    print(output_folder)


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python fix_positions.py <roi_config_file> <results_folder> <output_folder> [valmm] [valpixel]")
        sys.exit(1)

    config_path = sys.argv[1]
    results_folder = sys.argv[2]
    output_folder = sys.argv[3]
    valmm = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    valpixel = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0

    fix_results(config_path, results_folder, output_folder, valmm, valpixel)
