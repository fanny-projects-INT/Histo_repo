"""Convert Brainreg probe tracks to IBL ``xyz_picks.json`` files.

Only the mouse and session date are required::
    conda activate ibl_env
    python convert_xyz.py VF087 2026_04_21
The database architecture and probe names are detected automatically.
"""

import argparse
import json
import re
from pathlib import Path

import numpy as np
from iblatlas.atlas import AllenAtlas


DATABASE_ROOT = Path(r"F:\coregistration_db")
ATLAS_RES_UM = 25
CCF_ORDER = "apdvml"

TRACK_NAME_PATTERN = re.compile(
    r"^(?P<subject>.+)_(?P<date>\d{4}_\d{2}_\d{2})_"
    r"(?P<probe>probe\d+)\.npy$",
    re.IGNORECASE,
)


def infer_output_path(track_npy: Path) -> Path:
    """Infer the corresponding session ALF directory from a track filename."""
    match = TRACK_NAME_PATTERN.match(track_npy.name)
    if match is None:
        raise ValueError(
            "Track filename must look like "
            "'<subject>_YYYY_MM_DD_probeNN.npy'; got "
            f"'{track_npy.name}'"
        )

    brainreg_dir = next(
        (parent for parent in track_npy.parents if parent.name.lower() == "brainreg"),
        None,
    )
    if brainreg_dir is None:
        raise ValueError(f"Could not find a Brainreg parent directory for: {track_npy}")

    subject_dir = brainreg_dir.parent
    subject = match.group("subject")
    if subject_dir.name.lower() != subject.lower():
        raise ValueError(
            f"Filename subject '{subject}' does not match folder '{subject_dir.name}'"
        )

    session_date = match.group("date")
    probe = match.group("probe").lower()
    return subject_dir / session_date / "alf" / probe / "xyz_picks.json"


def convert_track(track_npy: Path, output_json: Path | None = None) -> Path:
    track_npy = track_npy.expanduser().resolve()
    if not track_npy.is_file():
        raise FileNotFoundError(f"Track not found: {track_npy}")

    output_json = output_json or infer_output_path(track_npy)
    xyz_ccf = np.load(track_npy)

    if xyz_ccf.ndim != 2 or xyz_ccf.shape[1] != 3:
        raise ValueError(f"Invalid track shape {xyz_ccf.shape}; expected (N, 3)")
    if not np.isfinite(xyz_ccf).all():
        raise ValueError("Track contains NaN or infinite values")

    atlas = AllenAtlas(ATLAS_RES_UM)
    xyz_um = atlas.ccf2xyz(xyz_ccf, ccf_order=CCF_ORDER) * 1e6
    span_um = np.ptp(xyz_um, axis=0)

    output_json.parent.mkdir(parents=True, exist_ok=True)
    with output_json.open("w", encoding="utf-8") as stream:
        json.dump({"xyz_picks": xyz_um.tolist()}, stream, indent=2)

    print(f"Track:  {track_npy}")
    print(f"Points: {len(xyz_um)}")
    print(f"Span [ML AP DV] in um: {span_um}")
    print(f"Output: {output_json}")
    return output_json


def find_session_tracks(mouse: str, session: str) -> list[Path]:
    """Return every probe track for one mouse/session in probe-name order."""
    tracks_dir = (
        DATABASE_ROOT
        / mouse
        / "brainreg"
        / "segmentation"
        / "atlas_space"
        / "tracks"
    )
    if not tracks_dir.is_dir():
        raise FileNotFoundError(f"brainreg tracks directory not found: {tracks_dir}")

    tracks = sorted(tracks_dir.glob(f"{mouse}_{session}_probe*.npy"))
    if not tracks:
        raise FileNotFoundError(
            f"No track found for mouse {mouse}, session {session}, in {tracks_dir}"
        )
    return tracks


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert Brainreg tracks for one mouse/session to IBL xyz_picks.json"
    )
    parser.add_argument(
        "mouse",
        help="Mouse identifier, for example VF087",
    )
    parser.add_argument(
        "session",
        help="Session date in YYYY_MM_DD format, for example 2026_07_11",
    )
    args = parser.parse_args()

    if not re.fullmatch(r"\d{4}_\d{2}_\d{2}", args.session):
        parser.error("session must use the YYYY_MM_DD format")

    tracks = find_session_tracks(args.mouse, args.session)
    print(f"Found {len(tracks)} probe track(s) for {args.mouse} / {args.session}\n")
    for track in tracks:
        convert_track(track)
        print()


if __name__ == "__main__":
    main()
