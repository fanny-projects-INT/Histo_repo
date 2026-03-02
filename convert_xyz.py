"""
Create IBL xyz_picks.json from brainreg-segment track_0.npy / track_1.npy

Run in ibl_env:
    conda activate ibl_env
    python make_xyz_picks.py
"""

import json
from pathlib import Path

import numpy as np
from iblatlas.atlas import AllenAtlas


# =====================================================
# PARAMÈTRES (même logique que tes autres scripts)
# =====================================================

DATA_ROOT = Path(r"F:\Data_Mice")
SESSION_ID = "VF066_2025_12_05"

ATLAS_RES_UM = 25       # doit matcher brainreg (souvent 25)
CCF_ORDER = "apdvml"    # ordre brainreg export


# =====================================================
# PATHS (auto)
# =====================================================

SESSION_DIR = DATA_ROOT / SESSION_ID

TRACKS_DIR = (
    SESSION_DIR
    / "Brainreg"
    / "segmentation"
    / "atlas_space"
    / "tracks"
)


# =====================================================
# MAIN
# =====================================================

def write_xyz_picks_for_probe(atlas: AllenAtlas, probe: str, track_npy: Path):

    print("Probe   :", probe)
    print("Track   :", track_npy)

    # Load track
    xyz_ccf = np.load(track_npy)

    if xyz_ccf.ndim != 2 or xyz_ccf.shape[1] != 3:
        raise ValueError(f"Invalid track shape: {xyz_ccf.shape}")

    if not np.isfinite(xyz_ccf).all():
        raise ValueError("Track contains NaN/Inf values")

    # Convert to IBL xyz (mlapdv, microns)
    xyz_um = atlas.ccf2xyz(xyz_ccf, ccf_order=CCF_ORDER) * 1e6

    xyz_picks = {"xyz_picks": xyz_um.tolist()}

    # Sanity check
    span = xyz_um.max(axis=0) - xyz_um.min(axis=0)

    print("Points :", xyz_um.shape[0])
    print("Span µm [ML AP DV]:", span)
    print("First 3 points:\n", xyz_um[:3])

    # Save
    out_json = SESSION_DIR / "alf" / probe / "xyz_picks.json"
    out_json.parent.mkdir(parents=True, exist_ok=True)

    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(xyz_picks, f, indent=2)

    print("\n✅ Written:", out_json, "\n")


def main():

    if not SESSION_DIR.exists():
        raise FileNotFoundError(f"Session dir not found: {SESSION_DIR}")

    if not TRACKS_DIR.exists():
        raise FileNotFoundError(f"Tracks dir not found: {TRACKS_DIR}")

    print("Session :", SESSION_ID)
    print("Tracks dir:", TRACKS_DIR)

    # Detect available tracks -> probes
    track_map = [
        ("probe00", TRACKS_DIR / "track_0.npy"),
        ("probe01", TRACKS_DIR / "track_1.npy"),
    ]
    available = [(probe, p) for probe, p in track_map if p.exists()]

    if not available:
        raise FileNotFoundError(
            f"No track_0.npy or track_1.npy found in: {TRACKS_DIR}"
        )

    # Load atlas once
    atlas = AllenAtlas(ATLAS_RES_UM)

    # Process all detected probes
    for probe, track_npy in available:
        write_xyz_picks_for_probe(atlas, probe, track_npy)


if __name__ == "__main__":
    main()