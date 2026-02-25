"""
Create IBL xyz_picks.json from brainreg-segment track_0.npy

Run in iblenv:
    conda activate iblenv
    python make_xyz_picks.py
"""

import json
from pathlib import Path

import numpy as np
from iblatlas.atlas import AllenAtlas


# =====================================================
# CONFIG (EDIT HERE)
# =====================================================

# Mouse session folder
SESSION_DIR = Path(r"E:\Aurelien\Data_Mice\VF071_2025_12_18")

# Probe folder
PROBE = "probe00"  # "probe00" or "probe01"

# Atlas resolution (must match brainreg atlas)
ATLAS_RES_UM = 25  # usually 25 (allen_mouse_25um)

# Coordinate order in brainreg export
CCF_ORDER = "apdvml"

# =====================================================
# PATHS (auto, usually don't touch)
# =====================================================

TRACK_NPY = (
    SESSION_DIR
    / "Brainreg"
    / "segmentation"
    / "atlas_space"
    / "tracks"
    / "track_0.npy"
)

OUT_JSON = SESSION_DIR / "alf" / PROBE / "xyz_picks.json"


# =====================================================
# MAIN
# =====================================================

def main():

    if not SESSION_DIR.exists():
        raise FileNotFoundError(f"Session dir not found: {SESSION_DIR}")

    if not TRACK_NPY.exists():
        raise FileNotFoundError(f"Track file not found: {TRACK_NPY}")

    print("Session :", SESSION_DIR)
    print("Probe   :", PROBE)
    print("Track   :", TRACK_NPY)

    # Load atlas
    atlas = AllenAtlas(ATLAS_RES_UM)

    # Load track
    xyz_ccf = np.load(TRACK_NPY)

    if xyz_ccf.ndim != 2 or xyz_ccf.shape[1] != 3:
        raise ValueError(f"Invalid track shape: {xyz_ccf.shape}")

    if not np.isfinite(xyz_ccf).all():
        raise ValueError("Track contains NaN/Inf values")

    # Convert to IBL xyz (mlapdv, microns)
    xyz_um = atlas.ccf2xyz(xyz_ccf, ccf_order=CCF_ORDER) * 1e6

    xyz_picks = {
        "xyz_picks": xyz_um.tolist()
    }

    # Sanity check
    span = xyz_um.max(axis=0) - xyz_um.min(axis=0)

    print("Points :", xyz_um.shape[0])
    print("Span µm [ML AP DV]:", span)
    print("First 3 points:\n", xyz_um[:3])

    # Save
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)

    with open(OUT_JSON, "w", encoding="utf-8") as f:
        json.dump(xyz_picks, f, indent=2)

    print("\n✅ Written:", OUT_JSON)


if __name__ == "__main__":
    main()