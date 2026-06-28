import os
import argparse
from yt_dlp import YoutubeDL

def download_playlist(url, output_path="downloads", quality="320", progress_hook=None):
    """
    Downloads a YouTube playlist and converts the videos to MP3.
    """
    if not os.path.exists(output_path):
        os.makedirs(output_path)

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(output_path, '%(playlist_title|Single Videos)s', '%(title)s.%(ext)s'),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': quality,
        }],
        'ignoreerrors': True, # Continue downloading if an error occurs with a single video
        'nocheckcertificate': True,
        'noplaylist': False, # Ensure playlists are downloaded
    }

    if progress_hook:
        ydl_opts['progress_hooks'] = [progress_hook]

    try:
        with YoutubeDL(ydl_opts) as ydl:
            print(f"Starting download from: {url}")
            ydl.download([url])
            print("Download completed successfully!")
    except Exception as e:
        print(f"An error occurred: {e}")


def download_single_video(url, output_path="downloads", quality="320", playlist_name="Custom Playlist", progress_hook=None):
    """
    Downloads a single YouTube video and converts it to MP3.
    Saves into a 'Custom Playlist' subfolder by default.
    """
    if not os.path.exists(output_path):
        os.makedirs(output_path)

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(output_path, playlist_name, '%(title)s.%(ext)s'),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': quality,
        }],
        'ignoreerrors': True,
        'nocheckcertificate': True,
        'noplaylist': True,  # Only download the single video, not a playlist
    }

    if progress_hook:
        ydl_opts['progress_hooks'] = [progress_hook]

    with YoutubeDL(ydl_opts) as ydl:
        print(f"Downloading: {url}")
        ydl.download([url])
        print("Track download completed!")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download YouTube Playlist as 320kbps MP3")
    parser.add_argument("url", help="URL of the YouTube playlist to download")
    parser.add_argument("--output", "-o", default="downloads", help="Output directory (default: 'downloads')")
    args = parser.parse_args()

    download_playlist(args.url, args.output)
