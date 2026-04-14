# YouTube Playlist MP3 Downloader

A modern Python desktop application to download YouTube playlists and convert the videos into high-quality MP3 files. 

It comes with a fast, sleek, and responsive Graphical User Interface (GUI) built with `CustomTkinter` and `yt-dlp`.

## Features
- **Modern User Interface**: A clean dark/light UI to easily paste URLs and download your favorite songs.
- **Dynamic Audio Quality**: Allows you to select the exact bitrate you want before downloading (e.g., 320 kbps, 256 kbps, 128 kbps).
- **Smart Folder Organization**: Automatically creates a dedicated sub-folder inside `downloads/` named strictly after the YouTube Playlist name.
- **Real-time Progress Tracker**: Smooth real-time update of download speed and percentage so you know exactly how long is left.
- **Resilient**: If a video fails to download or is deleted, it skips to the next one instead of crashing.

## Prerequisites
- **Python 3.x**
- **FFmpeg**: Must be installed and added to your system's PATH (required by `yt-dlp` for audio extraction).

## Installation

1. Install the required Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage (GUI)

To start the desktop application:

```bash
python app.py
```

1. Enter your YouTube playlist or video URL in the text box.
2. Select your desired MP3 quality.
3. Click "Download" and watch the progress bar!

By default, the MP3 files will be saved into their own playlist folders inside the `downloads/` directory.

## Usage (CLI - Advanced)

If you prefer using the command line manually, you can still run `downloader.py` directly:

```bash
python downloader.py "YOUR_PLAYLIST_URL" -o "custom_folder_name"
```
