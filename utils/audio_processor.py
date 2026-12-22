import subprocess
import sys
from pathlib import Path
from typing import Callable, Optional

SUPPORTED_EXTENSIONS = ["mp3", "wav", "flac", "m4a", "ogg", "aiff", "aif"]


def separate_audio(
    input_path: Path,
    output_dir: Path,
    model: str = "htdemucs",
    shifts: int = 1,
    overlap: float = 0.25,
    progress_callback: Optional[Callable[[int, str], None]] = None,
):
    """Run Demucs to separate a song into vocals and accompaniment stems."""
    input_path = Path(input_path)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    if progress_callback:
        progress_callback(18, "Running Demucs AI separation…")

    command = [
        sys.executable, "-m", "demucs",
        "--two-stems=vocals",
        "-n", model,
        "--shifts", str(shifts),
        "--overlap", str(overlap),
        "-o", str(output_dir),
        str(input_path),
    ]

    completed = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=False,
        timeout=60 * 60,
    )
    if completed.returncode != 0:
        details = (completed.stderr or completed.stdout or "Demucs returned an unknown error")[-5000:]
        raise RuntimeError(f"Demucs failed:\n{details}")

    # Demucs output layout: output_dir/model/track_name/{vocals,no_vocals}.wav
    track_dir = output_dir / model / input_path.stem
    vocals = track_dir / "vocals.wav"
    instrumental = track_dir / "no_vocals.wav"

    if not vocals.exists() or not instrumental.exists():
        # Fall back to locating the expected files in case the output layout changes.
        candidates = list(output_dir.rglob("vocals.wav"))
        if candidates:
            track_dir = candidates[0].parent
            vocals = track_dir / "vocals.wav"
            instrumental = track_dir / "no_vocals.wav"

    if not vocals.exists() or not instrumental.exists():
        raise FileNotFoundError(
            "Demucs completed but the expected vocals.wav / no_vocals.wav files were not found."
        )

    if progress_callback:
        progress_callback(95, "Preparing download files…")
    return vocals, instrumental
