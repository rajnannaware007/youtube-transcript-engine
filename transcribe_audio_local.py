import io
import os
import sys
from pathlib import Path

import whisper

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

BASE_DIR = Path(__file__).parent
AUDIO_DIR = BASE_DIR / "audio"
OUTPUT_DIR = BASE_DIR / "output"
MODEL_NAME = os.environ.get("WHISPER_MODEL", "medium")

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

audio_files = sorted(AUDIO_DIR.glob("*.m4a"))
print(f"Found {len(audio_files)} audio files")
print(f"Loading Whisper model: {MODEL_NAME} ...")

model = whisper.load_model(MODEL_NAME)
print("Model loaded.\n")

for i, audio_file in enumerate(audio_files, 1):
    out_file = OUTPUT_DIR / (audio_file.stem + ".txt")
    if out_file.exists():
        print(f"[{i}/{len(audio_files)}] Skipping (exists): {audio_file.name}")
        continue

    print(f"[{i}/{len(audio_files)}] Transcribing: {audio_file.name}")
    result = model.transcribe(str(audio_file), language=None, task="transcribe")
    out_file.write_text(result["text"], encoding="utf-8")
    print(f"  -> Saved: {out_file.name}\n")

print("Done.")
