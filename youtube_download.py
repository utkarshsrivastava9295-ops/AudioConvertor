"""Download audio from a YouTube URL using yt-dlp."""
import os
import tempfile
import yt_dlp


def is_youtube_url(text: str) -> bool:
    """Return True if text looks like a YouTube URL."""
    text = (text or "").strip()
    return "youtube.com" in text or "youtu.be" in text


def download_youtube_audio(url: str, out_dir: str | None = None) -> str:
    """
    Download audio from a YouTube URL. Returns the path to the downloaded file.
    Uses a temp directory if out_dir is not provided.
    """
    url = url.strip()
    if not url:
        raise ValueError("URL is empty")
    if not is_youtube_url(url):
        raise ValueError("Not a YouTube URL")

    out_dir = out_dir or tempfile.gettempdir()
    out_tmpl = os.path.join(out_dir, "song_processor_yt_%(id)s.%(ext)s")

    opts = {
        "format": "bestaudio/best",
        "outtmpl": out_tmpl,
        "noplaylist": True,
        "quiet": True,
    }

    with yt_dlp.YoutubeDL(opts) as ydl:
        ydl.download([url])

    # Find the file we just wrote (outtmpl uses %(id)s.%(ext)s)
    for f in os.listdir(out_dir):
        if f.startswith("song_processor_yt_") and not f.endswith(".part"):
            return os.path.join(out_dir, f)
    raise RuntimeError("Download did not produce a file")
