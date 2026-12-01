from pathlib import Path

try:
    from mutagen import File as MutagenFile
except ImportError:  # the app still works, just with filenames as titles
    MutagenFile = None


def read_metadata(file_path: str) -> dict:
    """Read title / artist / album / duration. Missing tags stay empty ("")
    so the UI can show them in the current language."""
    path = Path(file_path)
    result = {"title": path.stem, "artist": "", "album": "", "duration": 0}
    if MutagenFile is None:
        return result

    try:
        audio = MutagenFile(file_path, easy=True)
        if audio is None:
            return result

        for key in ("title", "artist", "album"):
            values = audio.get(key)
            if values and str(values[0]).strip():
                result[key] = str(values[0]).strip()

        if audio.info and audio.info.length:
            result["duration"] = int(audio.info.length)
    except Exception:
        pass

    return result
