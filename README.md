# YouTube Playlist MP3 Downloader

A simple Python script to download YouTube playlists and convert the videos into high-quality 320kbps MP3 files.

## Features
- Downloads all videos from a given YouTube playlist URL.
- Automatically extracts audio and converts it to 320kbps MP3 format using `yt-dlp` and `ffmpeg`.
- Saves files with a clear `Index - Title.mp3` naming convention.
- If a video fails to download, it skips to the next one instead of crashing.

## Prerequisites
- **Python 3.x**
- **FFmpeg**: Must be installed and added to your system's PATH (required by `yt-dlp` for audio extraction).

## Installation

1. Install the required Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the script from the terminal, providing the playlist URL as an argument:

```bash
python downloader.py "YOUR_PLAYLIST_URL"
```

By default, the MP3 files will be saved in the `downloads/` directory.

### Options
- `url`: The URL of the YouTube playlist to download (positional argument).
- `-o OUTPUT`, `--output OUTPUT`: Specify a custom output directory (default: `downloads`).

Example with a custom output folder:
```bash
python downloader.py "YOUR_PLAYLIST_URL" -o "my_music"
```
