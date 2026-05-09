import io
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

GROQ_API_KEY = os.environ.get("GROQ_API_KEY")
if not GROQ_API_KEY:
    sys.exit("Error: GROQ_API_KEY not set. Copy .env.example to .env and add your key.")

BASE_DIR = Path(__file__).parent
AUDIO_DIR = BASE_DIR / "audio"
OUTPUT_DIR = BASE_DIR / "output"
FFMPEG = os.environ.get("FFMPEG_PATH", str(BASE_DIR / "ffmpeg.exe"))

OUTPUT_DIR.mkdir(exist_ok=True)
client = Groq(api_key=GROQ_API_KEY)

files = sorted(AUDIO_DIR.glob("*.m4a"))
print(f"Found {len(files)} files\n")

for i, audio_file in enumerate(files, 1):
    out_path = OUTPUT_DIR / (audio_file.stem + ".txt")
    if out_path.exists():
        print(f"[{i}/{len(files)}] Skip (exists): {audio_file.name}")
        continue

    size_mb = audio_file.stat().st_size / 1024**2
    print(f"[{i}/{len(files)}] Transcribing: {audio_file.name} ({size_mb:.1f} MB)")

    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as tmp:
        tmp_path = tmp.name

    subprocess.run([
        FFMPEG, "-y", "-i", str(audio_file),
        "-ar", "16000", "-ac", "1", "-b:a", "32k", tmp_path
    ], capture_output=True)

    comp_mb = Path(tmp_path).stat().st_size / 1024**2
    print(f"  Compressed: {size_mb:.1f} MB -> {comp_mb:.1f} MB")

    try:
        with open(tmp_path, "rb") as f:
            result = client.audio.transcriptions.create(
                file=(audio_file.stem + ".mp3", f),
                model="whisper-large-v3",
                response_format="verbose_json",
            )
        Path(tmp_path).unlink(missing_ok=True)

        transcript = result.text.strip()
        out_path.write_text(
            f"File: {audio_file.name}\n"
            f"Duration: {getattr(result, 'duration', 'unknown')}s\n"
            f"{'='*60}\n\n"
            f"{transcript}\n",
            encoding="utf-8"
        )
        words = len(transcript.split())
        print(f"  Done: {words} words | Preview: {transcript[:150]}...\n")

    except Exception as e:
        Path(tmp_path).unlink(missing_ok=True)
        print(f"  ERROR: {e}\n")

print(f"Done. Transcripts saved to: {OUTPUT_DIR}")
