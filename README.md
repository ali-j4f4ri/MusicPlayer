# 平成ウェーブ · HEISEI WAVE

A small desktop music player that looks and feels like 1990s Japanese
desktop software — grey bevelled windows, gradient title bars, an LCD
display and a sunset city-pop mascot — in **Japanese and English**.

## Features
- Add songs or whole folders; your library is remembered (SQLite)
- Play / pause / stop / previous / next, seek bar, volume (remembered too)
- LCD-style display with a little LED spectrum animation
- **Language switch**: 日本語 + English · 日本語 only · English only
  (sidebar button or *View* menu — your choice is saved)
- Search by title / artist / album

## Run
```bash
python -m venv .venv
# Windows:      .venv\Scripts\activate
# Linux/macOS:  source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Needs Python 3.10+. If a format won't play, try MP3, WAV, FLAC or OGG.
For the most authentic look on Windows, the app uses *MS PGothic / MS Gothic*
when available, with fallbacks for other systems.

## Files
```
main.py            entry point
core/database.py   library + settings (SQLite)
core/metadata.py   reads tags with mutagen
core/i18n.py       all Japanese / English text lives here
ui/theme.py        the retro stylesheet and colours
ui/widgets.py      panels, mascot scene, spectrum display
ui/main_window.py  the window itself
assets/mascot.png  artwork (transparent background)
```

Library database location:
- Windows: `%APPDATA%/HEISEI_WAVE/heisei_wave.db`
- Linux: `~/.local/share/HEISEI_WAVE/heisei_wave.db`
- macOS: `~/Library/Application Support/HEISEI_WAVE/heisei_wave.db`

An old CITY_POP library is imported automatically the first time, if found.
