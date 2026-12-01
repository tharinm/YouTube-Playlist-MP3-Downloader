import os
import shutil
import argparse
from yt_dlp import YoutubeDL


_BUNDLE_DIR = os.path.dirname(os.path.abspath(__file__))


def _ffmpeg_location():
    """
    ffmpeg.exe/ffprobe.exe ship next to this file. yt-dlp only searches PATH,
    so point it at the bundled copies rather than relying on the cwd.
    """
    if os.path.exists(os.path.join(_BUNDLE_DIR, 'ffmpeg.exe')):
        return _BUNDLE_DIR
    return None


def _available_js_runtimes():
    """
    YouTube now needs a JavaScript runtime to solve signature/n challenges.
    yt-dlp only enables deno by default, so enable whichever runtimes are
    actually installed. Returns a dict suitable for the 'js_runtimes' option.
    """
    return {name: {} for name in ("deno", "node", "bun") if shutil.which(name)}


def _sanitize_folder_name(name):
    """Strip characters that Windows does not allow in folder names."""
    if not name:
        return ""
    cleaned = "".join("_" if c in '<>:"/\\|?*' else c for c in name.strip())
    return cleaned.rstrip(". ")


def download_playlist(url, output_path="downloads", quality="320", folder_name=None, progress_hook=None):
    """
    Downloads a YouTube playlist and converts the videos to MP3.
    """
    if not os.path.exists(output_path):
        os.makedirs(output_path)

    subfolder = _sanitize_folder_name(folder_name) or '%(playlist_title|Single Videos)s'

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(output_path, subfolder, '%(title)s.%(ext)s'),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': quality,
        }],
        'ignoreerrors': True, # Continue downloading if an error occurs with a single video
        'nocheckcertificate': True,
        'noplaylist': False, # Ensure playlists are downloaded
    }

    runtimes = _available_js_runtimes()
    if runtimes:
        ydl_opts['js_runtimes'] = runtimes

    ffmpeg_dir = _ffmpeg_location()
    if ffmpeg_dir:
        ydl_opts['ffmpeg_location'] = ffmpeg_dir

    if progress_hook:
        ydl_opts['progress_hooks'] = [progress_hook]

    try:
        with YoutubeDL(ydl_opts) as ydl:
            print(f"Starting download from: {url}")
            retcode = ydl.download([url])
    except Exception as e:
        print(f"An error occurred: {e}")
        return 1

    # ignoreerrors swallows per-video failures, so the return code is the only
    # signal that some items did not download.
    if retcode:
        print("Download finished, but some items failed.")
    else:
        print("Download completed successfully!")
    return retcode


def download_single_video(url, output_path="downloads", quality="320", playlist_name="Custom Playlist", progress_hook=None):
    """
    Downloads a single YouTube video and converts it to MP3.
    Saves into a 'Custom Playlist' subfolder by default.
    """
    if not os.path.exists(output_path):
        os.makedirs(output_path)

    subfolder = _sanitize_folder_name(playlist_name) or "Custom Playlist"

    ydl_opts = {
        'format': 'bestaudio/best',
        'outtmpl': os.path.join(output_path, subfolder, '%(title)s.%(ext)s'),
        'postprocessors': [{
            'key': 'FFmpegExtractAudio',
            'preferredcodec': 'mp3',
            'preferredquality': quality,
        }],
        'ignoreerrors': True,
        'nocheckcertificate': True,
        'noplaylist': True,  # Only download the single video, not a playlist
    }

    runtimes = _available_js_runtimes()
    if runtimes:
        ydl_opts['js_runtimes'] = runtimes

    ffmpeg_dir = _ffmpeg_location()
    if ffmpeg_dir:
        ydl_opts['ffmpeg_location'] = ffmpeg_dir

    if progress_hook:
        ydl_opts['progress_hooks'] = [progress_hook]

    with YoutubeDL(ydl_opts) as ydl:
        print(f"Downloading: {url}")
        retcode = ydl.download([url])

    if retcode:
        raise RuntimeError(f"Download failed: {url}")
    print("Track download completed!")
    return retcode


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Download YouTube Playlist as 320kbps MP3")
    parser.add_argument("url", help="URL of the YouTube playlist to download")
    parser.add_argument("--output", "-o", default="downloads", help="Output directory (default: 'downloads')")
    args = parser.parse_args()

    download_playlist(args.url, args.output)
