"""Japanese / English text.

Three display modes:
  "both" - 日本語 / English  (default, like a bilingual 90s Japanese app)
  "jp"   - 日本語 only
  "en"   - English only
"""

MODES = ("both", "jp", "en")
_mode = "both"

STRINGS = {
    # window / brand
    "app_title":     ("平成ウェーブ", "HEISEI WAVE"),
    "tagline":       ("夜更かしのおともに", "Late-night company"),
    # sidebar
    "sec_menu":      ("メニュー", "MENU"),
    "nav_library":   ("ライブラリ", "Library"),
    "nav_queue":     ("再生中", "Now Playing"),
    "sec_add":       ("曲を入れる", "ADD MUSIC"),
    "add_files":     ("曲を追加", "Add songs"),
    "add_folder":    ("フォルダ追加", "Add folder"),
    "language":      ("言語", "Language"),
    "sidebar_note":  ("ゆっくり聴こう。\nいい曲は逃げないよ。",
                      "Take your time.\nGood songs don't run away."),
    # panels
    "panel_player":  ("プレーヤー", "Player"),
    "panel_library": ("みんなの曲", "Your Songs"),
    "mascot_title":  ("ミュージックガール", "Music Girl"),
    # player
    "nothing":       ("まだ何も流れていません", "Nothing playing yet"),
    "pick_song":     ("曲を選んでね", "Pick a song to start"),
    "volume":        ("音量", "VOLUME"),
    "prev":          ("前へ", "Prev"),
    "next":          ("次へ", "Next"),
    # table
    "col_title":     ("タイトル", "TITLE"),
    "col_artist":    ("アーティスト", "ARTIST"),
    "col_album":     ("アルバム", "ALBUM"),
    "col_length":    ("時間", "TIME"),
    "search":        ("曲名・アーティストで検索…", "Search songs or artists…"),
    "remove":        ("リストから外す", "Remove"),
    "unknown_artist": ("不明なアーティスト", "Unknown artist"),
    "unknown_album":  ("不明なアルバム", "Unknown album"),
    "empty_library": ("まだ曲がありません。\n左の「曲を追加」から\n好きな曲を入れてみよう！",
                      "Nothing here yet.\nUse “Add songs” on the left\nto bring in your favourites!"),
    "no_match":      ("見つかりませんでした…", "Couldn't find anything…"),
    # status bar
    "lcd_play":      ("再生", "PLAY"),
    "lcd_pause":     ("一時停止", "PAUSE"),
    "lcd_stop":      ("停止", "STOP"),
    "tip_play":      ("再生 / 一時停止", "Play / Pause"),
    "tip_stop":      ("停止", "Stop"),
    "tip_prev":      ("前の曲", "Previous song"),
    "tip_next":      ("次の曲", "Next song"),
    "st_ready":      ("準備OK！いつでもどうぞ", "Ready when you are"),
    "st_playing":    ("♪ 再生中", "Now playing"),
    "st_paused":     ("一時停止中", "Paused"),
    "st_stopped":    ("停止しました", "Stopped"),
    "st_queue":      ("再生中の曲を表示しています", "Showing what's playing"),
    "st_added":      ("{n}曲を追加しました", "Added {n} song(s)"),
    "st_removed":    ("リストから外しました", "Removed from your list"),
    "st_count":      ("{n}曲", "{n} songs"),
    "st_bad":        ("このファイルは再生できませんでした", "Couldn't play this file"),
    # dialogs / menus
    "dlg_add":       ("曲を追加", "Add songs"),
    "dlg_folder":    ("音楽フォルダを選んでください", "Choose a music folder"),
    "dlg_audio":     ("音楽ファイル", "Audio files"),
    "dlg_all":       ("すべてのファイル", "All files"),
    "err_title":     ("再生エラー", "Playback error"),
    "err_body":      ("うまく再生できませんでした。\nMP3・WAV・FLAC・OGG などで試してみてね。",
                      "Sorry, that file wouldn't play.\nTry MP3, WAV, FLAC or OGG instead."),
    "m_file":        ("ファイル(&F)", "&File"),
    "m_view":        ("表示(&V)", "&View"),
    "m_help":        ("ヘルプ(&H)", "&Help"),
    "m_exit":        ("終了(&X)", "E&xit"),
    "m_about":       ("平成ウェーブについて…", "About Heisei Wave…"),
    "about_body":    ("平成ウェーブ  v0.2\n\n90年代の日本のソフトみたいな、\nちいさな音楽プレーヤー。\n\nゆっくり、好きな曲を聴いてね。",
                      "Heisei Wave  v0.2\n\nA small music player inspired by\n1990s Japanese desktop software.\n\nTake it slow, and enjoy your music."),
    "lang_both":     ("日本語 + English", "日本語 + English"),
    "lang_jp":       ("日本語のみ", "日本語 only"),
    "lang_en":       ("English only", "English only"),
}


def set_mode(mode: str) -> None:
    global _mode
    _mode = mode if mode in MODES else "both"


def mode() -> str:
    return _mode


def t(key: str, **fmt) -> str:
    jp, en = STRINGS[key]
    if fmt:
        jp, en = jp.format(**fmt), en.format(**fmt)
    if _mode == "jp":
        return jp
    if _mode == "en":
        return en
    # both: single-line strings are joined with " / ", multi-line stay paired
    if "\n" in jp:
        return jp + "\n" + en
    return f"{jp} / {en}"
