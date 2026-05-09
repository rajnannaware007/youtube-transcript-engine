# YouTube Audio Downloader & Transcriber

Download audio from a YouTube channel and transcribe it using Groq's Whisper API.

## Features

- Download entire YouTube channel audio as `.m4a` files
- Skip already-downloaded files via archive
- Transcribe audio using Groq `whisper-large-v3` (cloud, fast, free tier available)
- Live download progress monitor
- Cleanup tool for corrupt/zero-byte files

## Setup

### 1. Clone & install dependencies

```bash
git clone <repo-url>
cd transcripts
pip install yt-dlp groq rich python-dotenv
```

### 2. Download ffmpeg

Download [ffmpeg](https://ffmpeg.org/download.html) and place `ffmpeg.exe` in the project root.

### 3. Configure environment

```bash
cp .env.example .env
```

Edit `.env` and fill in your values:

```
GROQ_API_KEY=your_groq_api_key_here
CHANNEL_URL=https://www.youtube.com/@yourchannel/videos
```

Scripts auto-load `.env` on startup — no manual export needed.

### 4. YouTube cookies (for age-restricted or member content)

Export your YouTube cookies to `cookies.txt` using a browser extension like [Get cookies.txt LOCALLY](https://chromewebstore.google.com/detail/get-cookiestxt-locally/cclelndahbckbenkjhflpdbgdldlbecc). Place the file in the project root. **Never commit this file.**

## Usage

### Download audio from a channel

Edit `CHANNEL_URL` in `download_channel_audio.py`, then:

```bash
python download_channel_audio.py
```

Downloads all videos as `.m4a` to `audio/`. Resumes safely if interrupted.

### Monitor download progress

```bash
python download_progress_monitor.py
```

Live dashboard showing files downloaded, speed, ETA.

### Transcribe audio files

```bash
python transcribe_audio_groq.py
```

Transcribes all `.m4a` files from the configured `AUDIO_DIR` using Groq. Saves `.txt` transcripts to `output/`. Skips files already transcribed.

**Groq free tier limit:** 7,200 seconds of audio per hour. For large batches, the script will hit rate limits — re-run after the cooldown.

### Fix corrupt/zero-byte files

If the download was interrupted mid-file:

```bash
python fix_corrupt_downloads.py
```

Finds zero-byte `.m4a` files, removes them from the download archive, and deletes them so they get re-downloaded on the next run.

## Project structure

```
.
├── download_channel_audio.py      # Download channel audio via yt-dlp
├── download_youtube_subtitles.py  # Download YouTube auto-subtitles (alternative to Whisper)
├── download_progress_monitor.py   # Live download progress dashboard
├── transcribe_audio_groq.py       # Transcribe audio via Groq Whisper API
├── transcribe_audio_local.py      # Transcribe audio via local Whisper model
├── fix_corrupt_downloads.py       # Clean up corrupt/incomplete downloads
├── .env.example                   # Environment variable template
└── .gitignore
```

## Notes

- `cookies.txt` and `.env` are gitignored — never commit them
- `audio/` and `output/` directories are gitignored — add your own storage path
- Tested on Windows 11 with Python 3.13
