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
OUTPUT_DIR = BASE_DIR / "output"
COOKIES_FILE = BASE_DIR / "cookies.txt"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def run():
    cmd = [
        sys.executable, "-m", "yt_dlp",
        "--cookies", str(COOKIES_FILE),
        "--write-auto-subs",
        "--write-subs",
        "--sub-langs", "en,hi,en-IN",
        "--skip-download",
        "--convert-subs", "srt",
        "--output", str(OUTPUT_DIR / "%(upload_date)s - %(title)s.%(ext)s"),
        "--ignore-errors",
        "--no-warnings",
        "--progress",
        CHANNEL_URL,
    ]

    print(f"Channel : {CHANNEL_URL}")
    print(f"Save to : {OUTPUT_DIR}")
    print(f"Cookies : {COOKIES_FILE}")
    print("=" * 60)
    print("Downloading subtitles (no video)...")

    subprocess.run(cmd)
    print(f"\nDone. Files saved to: {OUTPUT_DIR}")


if __name__ == "__main__":
    run()
