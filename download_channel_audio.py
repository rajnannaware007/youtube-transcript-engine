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
COOKIES_FILE = BASE_DIR / "cookies.txt"
ARCHIVE_FILE = BASE_DIR / "audio_archive.txt"
FFMPEG = os.environ.get("FFMPEG_PATH", str(BASE_DIR / "ffmpeg.exe"))

AUDIO_DIR.mkdir(parents=True, exist_ok=True)

cmd = [
    sys.executable, "-m", "yt_dlp",
    "--cookies", str(COOKIES_FILE),
    "--js-runtimes", "node",
    "--ffmpeg-location", FFMPEG,
    "--extract-audio",
    "--audio-format", "m4a",
    "--audio-quality", "0",
    "--output", str(AUDIO_DIR / "%(upload_date)s - %(title)s.%(ext)s"),
    "--download-archive", str(ARCHIVE_FILE),
    "--ignore-errors",
    "--retries", "5",
    "--fragment-retries", "5",
    "--continue",
    "--progress",
    CHANNEL_URL,
]

print(f"Channel : {CHANNEL_URL}")
print(f"Save to : {AUDIO_DIR}")
print(f"Archive : {ARCHIVE_FILE}  (skips already downloaded)")
print("=" * 60)
print("Downloading audio... Safe to stop and restart — resumes from where it left off.")

subprocess.run(cmd)
print(f"\nDone. Audio saved to: {AUDIO_DIR}")
