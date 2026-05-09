import io
import os
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

CHANNEL_URL = os.environ.get("CHANNEL_URL")
if not CHANNEL_URL:
    sys.exit("Error: CHANNEL_URL not set. Add it to your .env file.")

BASE_DIR = Path(__file__).parent
AUDIO_DIR = BASE_DIR / "audio"
ARCHIVE_FILE = BASE_DIR / "audio_archive.txt"
COOKIES_FILE = BASE_DIR / "cookies.txt"

zero_files = [f for f in AUDIO_DIR.glob("*.m4a") if f.stat().st_size == 0]
print(f"Found {len(zero_files)} zero-byte files")

if not zero_files:
    print("Nothing to fix.")
    sys.exit(0)

zero_keys = {}
for f in zero_files:
    parts = f.stem.split(" - ", 1)
    if len(parts) == 2:
        date, title = parts[0].strip(), parts[1].strip()
        zero_keys[f"{date}_{title}"] = f

print("Fetching playlist metadata to find video IDs...")
result = subprocess.run(
    [
        sys.executable, "-m", "yt_dlp",
        "--cookies", str(COOKIES_FILE),
        "--flat-playlist",
        "--print", "%(id)s\t%(upload_date)s\t%(title)s",
        "--no-warnings",
        CHANNEL_URL,
    ],
    capture_output=True, text=True, encoding="utf-8", errors="replace"
)

ids_to_remove = set()
for line in result.stdout.splitlines():
    parts = line.split("\t", 2)
    if len(parts) != 3:
        continue
    vid_id, upload_date, title = parts
    key = f"{upload_date}_{title}"
    if key in zero_keys:
        ids_to_remove.add(vid_id)
        print(f"  Matched: {vid_id} -> {zero_keys[key].name}")

print(f"\n{len(ids_to_remove)} IDs to remove from archive")

if ARCHIVE_FILE.exists():
    lines = ARCHIVE_FILE.read_text(encoding="utf-8").splitlines()
    kept = [l for l in lines if l.split()[-1] not in ids_to_remove]
    removed_count = len(lines) - len(kept)
    ARCHIVE_FILE.write_text("\n".join(kept) + "\n", encoding="utf-8")
    print(f"Removed {removed_count} entries from archive")

for f in zero_files:
    f.unlink()
    print(f"Deleted: {f.name}")

print(f"\nDone. Restart download_channel_audio.py to re-download {len(zero_files)} files.")
