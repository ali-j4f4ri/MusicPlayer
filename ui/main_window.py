from pathlib import Path

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QAction, QActionGroup, QIcon, QPixmap
from PySide6.QtMultimedia import QAudioOutput, QMediaPlayer
from PySide6.QtWidgets import (
    QAbstractItemView, QFileDialog, QFrame, QHBoxLayout, QHeaderView, QLabel,
    QLineEdit, QMainWindow, QMessageBox, QPushButton, QSlider, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget,
)

from core import i18n
from core.database import MusicDatabase
from core.i18n import t
from core.metadata import read_metadata
from ui.widgets import ElidedLabel, MascotView, Panel, Visualizer

AUDIO_EXTENSIONS = (".mp3", ".wav", ".flac", ".ogg", ".m4a", ".aac", ".wma")

# project_root/assets/mascot.png   (this file lives in project_root/ui/)
ASSETS = Path(__file__).resolve().parent.parent / "assets"
MASCOT_IMAGE = ASSETS / "mascot.png"

OLD_UNKNOWN = {"", "Unknown Artist", "Unknown Album"}


def time_string(seconds):
    seconds = max(0, int(seconds))
    return f"{seconds // 60:02d}:{seconds % 60:02d}"


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.resize(1100, 720)
        self.setMinimumSize(900, 640)
        if MASCOT_IMAGE.exists():
            self.setWindowIcon(QIcon(QPixmap(str(MASCOT_IMAGE))))

        self.db = MusicDatabase()
        i18n.set_mode(self.db.get_setting("language", "both"))

        self.tracks = []
        self.current_path = None          # we follow the song by path, so
        self.user_is_seeking = False      # re-sorting never confuses us
        self._status = ("st_ready", {})

        self.player = QMediaPlayer(self)
        self.audio = QAudioOutput(self)
        self.player.setAudioOutput(self.audio)
        volume = int(self.db.get_setting("volume", "72"))
        self.audio.setVolume(volume / 100)

        self._build_ui(volume)
        self._connect_signals()
        self.tracks = self.db.get_tracks()
        self.retranslate()

    # ------------------------------------------------------------------
    # building the window
    # ------------------------------------------------------------------
    def _build_ui(self, volume):
        root = QWidget()
        root.setObjectName("root")
        self.setCentralWidget(root)
        outer = QHBoxLayout(root)
        outer.setContentsMargins(10, 10, 10, 6)
        outer.setSpacing(10)

        outer.addWidget(self._build_sidebar())
        right = QVBoxLayout()
        right.setSpacing(10)
        right.addWidget(self._build_player(volume))
        right.addWidget(self._build_library(), 1)
        outer.addLayout(right, 1)

        self._build_menus()
        self._build_status_bar()

    def _build_sidebar(self):
        self.side_panel = Panel("HEISEI_WAVE.EXE")
        self.side_panel.setFixedWidth(262)
        lay = self.side_panel.body_layout
        lay.setSpacing(6)

        self.brand = QLabel()
        self.brand.setObjectName("brand")
        self.brand.setTextFormat(Qt.TextFormat.RichText)
        self.tagline = QLabel()
        self.tagline.setObjectName("tagline")
        lay.addWidget(self.brand)
        lay.addWidget(self.tagline)

        mascot_frame = QFrame()
        mascot_frame.setObjectName("lcd")  # reuse the sunken frame look
        mf = QVBoxLayout(mascot_frame)
        mf.setContentsMargins(2, 2, 2, 2)
        self.mascot = MascotView(MASCOT_IMAGE)
        mf.addWidget(self.mascot)
        lay.addWidget(mascot_frame, 1)

        self.sec_menu = QLabel(); self.sec_menu.setObjectName("section")
        lay.addWidget(self.sec_menu)
        self.library_nav = QPushButton(); self.library_nav.setObjectName("nav")
        self.queue_nav = QPushButton(); self.queue_nav.setObjectName("nav")
        for b in (self.library_nav, self.queue_nav):
            b.setCheckable(True)
            lay.addWidget(b)
        self.library_nav.setChecked(True)

        self.sec_add = QLabel(); self.sec_add.setObjectName("section")
        lay.addWidget(self.sec_add)
        self.add_files_btn = QPushButton(); self.add_files_btn.setObjectName("primary")
        self.add_folder_btn = QPushButton()
        self.lang_btn = QPushButton()
        lay.addWidget(self.add_files_btn)
        lay.addWidget(self.add_folder_btn)
        lay.addSpacing(4)
        lay.addWidget(self.lang_btn)

        self.note = QLabel(); self.note.setObjectName("muted")
        self.note.setWordWrap(True)
        lay.addWidget(self.note)
        return self.side_panel

    def _build_player(self, volume):
        self.player_panel = Panel()
        lay = self.player_panel.body_layout

        # --- LCD display ---------------------------------------------
        lcd = QFrame(); lcd.setObjectName("lcd")
        lcd_lay = QVBoxLayout(lcd)
        lcd_lay.setContentsMargins(12, 8, 12, 8)
        lcd_lay.setSpacing(4)

        top = QHBoxLayout()
        text_col = QVBoxLayout()
        text_col.setSpacing(2)
        self.now_title = ElidedLabel(); self.now_title.setObjectName("lcdTitle")
        self.now_artist = ElidedLabel(); self.now_artist.setObjectName("lcdSub")
        text_col.addStretch()
        text_col.addWidget(self.now_title)
        text_col.addWidget(self.now_artist)
        text_col.addStretch()
        top.addLayout(text_col, 1)
        self.visualizer = Visualizer()
        self.visualizer.setFixedSize(200, 62)
        top.addWidget(self.visualizer)
        lcd_lay.addLayout(top)

        bottom = QHBoxLayout()
        self.lcd_status = QLabel(); self.lcd_status.setObjectName("lcdStatus")
        self.time_label = QLabel("00:00 / 00:00"); self.time_label.setObjectName("lcdTime")
        bottom.addWidget(self.lcd_status)
        bottom.addStretch()
        bottom.addWidget(self.time_label)
        lcd_lay.addLayout(bottom)
        lay.addWidget(lcd)

        # --- seek bar --------------------------------------------------
        self.position_slider = QSlider(Qt.Orientation.Horizontal)
        self.position_slider.setRange(0, 0)
        lay.addWidget(self.position_slider)

        # --- transport + volume ---------------------------------------
        row = QHBoxLayout()
        row.setSpacing(4)
        self.prev_btn = QPushButton("◀◀")
        self.play_btn = QPushButton("▶"); self.play_btn.setObjectName("primary")
        self.stop_btn = QPushButton("■")
        self.next_btn = QPushButton("▶▶")
        for b in (self.prev_btn, self.play_btn, self.stop_btn, self.next_btn):
            b.setObjectName("transport" if b is not self.play_btn else "primary")
            if b is self.play_btn:
                b.setMinimumWidth(60)
            else:
                b.setMinimumWidth(48)
            row.addWidget(b)
        row.addStretch()
        self.volume_label = QLabel(); self.volume_label.setObjectName("section")
        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(volume)
        self.volume_slider.setFixedWidth(130)
        row.addWidget(self.volume_label)
        row.addWidget(self.volume_slider)
        lay.addLayout(row)
        return self.player_panel

    def _build_library(self):
        self.library_panel = Panel()
        lay = self.library_panel.body_layout

        top = QHBoxLayout()
        self.search = QLineEdit()
        top.addWidget(self.search, 1)
        self.remove_btn = QPushButton()
        top.addWidget(self.remove_btn)
        lay.addLayout(top)

        self.table = QTableWidget(0, 4)
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        for col in (1, 2, 3):
            header.setSectionResizeMode(col, QHeaderView.ResizeMode.ResizeToContents)
        header.setHighlightSections(False)
        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(24)
        self.table.setShowGrid(False)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setMinimumHeight(200)
        lay.addWidget(self.table, 1)

        self.empty_label = QLabel()
        self.empty_label.setObjectName("empty")
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(self.empty_label, 1)
        return self.library_panel

    def _build_menus(self):
        bar = self.menuBar()
        self.file_menu = bar.addMenu("")
        self.add_action = QAction(self); self.add_action.triggered.connect(self.add_files)
        self.folder_action = QAction(self); self.folder_action.triggered.connect(self.add_folder)
        self.exit_action = QAction(self); self.exit_action.triggered.connect(self.close)
        self.file_menu.addAction(self.add_action)
        self.file_menu.addAction(self.folder_action)
        self.file_menu.addSeparator()
        self.file_menu.addAction(self.exit_action)

        self.view_menu = bar.addMenu("")
        group = QActionGroup(self)
        group.setExclusive(True)
        self.lang_actions = {}
        for mode in i18n.MODES:
            action = QAction(i18n.STRINGS[f"lang_{mode}"][0], self)
            action.setCheckable(True)
            action.triggered.connect(lambda _=False, m=mode: self.set_language(m))
            group.addAction(action)
            self.view_menu.addAction(action)
            self.lang_actions[mode] = action

        self.help_menu = bar.addMenu("")
        self.about_action = QAction(self); self.about_action.triggered.connect(self.show_about)
        self.help_menu.addAction(self.about_action)

    def _build_status_bar(self):
        bar = self.statusBar()
        bar.setSizeGripEnabled(False)
        self.status_msg = QLabel()
        self.status_count = QLabel()
        bar.addWidget(self.status_msg, 1)
        bar.addPermanentWidget(self.status_count)

    # ------------------------------------------------------------------
    # language
    # ------------------------------------------------------------------
    def _brand_html(self):
        jp, en = i18n.STRINGS["app_title"]
        mode = i18n.mode()
        if mode == "jp":
            return f"<span style='font-size:24px'>{jp}</span>"
        if mode == "en":
            return f"<span style='font-size:22px;letter-spacing:2px'>{en}</span>"
        return (f"<span style='font-size:24px'>{jp}</span><br>"
                f"<span style='font-size:12px;letter-spacing:4px'>{en}</span>")

    def set_language(self, mode):
        i18n.set_mode(mode)
        self.db.set_setting("language", mode)
        self.retranslate()

    def cycle_language(self):
        order = list(i18n.MODES)
        nxt = order[(order.index(i18n.mode()) + 1) % len(order)]
        self.set_language(nxt)

    def retranslate(self):
        mode = i18n.mode()
        self.setWindowTitle(i18n.STRINGS["app_title"][0] + "  " + i18n.STRINGS["app_title"][1]
                            if mode == "both" else t("app_title"))
        self.brand.setText(self._brand_html())
        self.tagline.setText(t("tagline"))
        self.sec_menu.setText(t("sec_menu"))
        self.library_nav.setText("♫  " + t("nav_library"))
        self.queue_nav.setText("▶  " + t("nav_queue"))
        self.sec_add.setText(t("sec_add"))
        self.add_files_btn.setText("＋ " + t("add_files"))
        self.add_folder_btn.setText("＋ " + t("add_folder"))
        self.lang_btn.setText("🌐 " + t("language") + "  [" + {"both": "JP+EN", "jp": "JP", "en": "EN"}[mode] + "]")
        self.note.setText(t("sidebar_note"))

        self.player_panel.set_title("♪ " + t("panel_player"))
        self.library_panel.set_title("☷ " + t("panel_library"))
        self.volume_label.setText(t("volume"))
        self.prev_btn.setToolTip(t("tip_prev"))
        self.play_btn.setToolTip(t("tip_play"))
        self.stop_btn.setToolTip(t("tip_stop"))
        self.next_btn.setToolTip(t("tip_next"))

        self.search.setPlaceholderText(t("search"))
        self.remove_btn.setText(t("remove"))
        self.table.setHorizontalHeaderLabels(
            [t("col_title"), t("col_artist"), t("col_album"), t("col_length")]
        )

        self.file_menu.setTitle(t("m_file"))
        self.view_menu.setTitle(t("m_view"))
        self.help_menu.setTitle(t("m_help"))
        self.add_action.setText(t("add_files") + "…")
        self.folder_action.setText(t("add_folder") + "…")
        self.exit_action.setText(t("m_exit"))
        self.about_action.setText(t("m_about"))
        self.lang_actions[mode].setChecked(True)

        self.refresh_table()
        self._refresh_now_playing()
        self._refresh_play_state()
        self.set_status(*self._status[:1], **self._status[1])

    # ------------------------------------------------------------------
    # signals
    # ------------------------------------------------------------------
    def _connect_signals(self):
        self.add_files_btn.clicked.connect(self.add_files)
        self.add_folder_btn.clicked.connect(self.add_folder)
        self.lang_btn.clicked.connect(self.cycle_language)

        self.play_btn.clicked.connect(self.toggle_playback)
        self.stop_btn.clicked.connect(self.stop)
        self.prev_btn.clicked.connect(self.previous_track)
        self.next_btn.clicked.connect(self.next_track)
        self.remove_btn.clicked.connect(self.remove_selected)

        self.table.cellDoubleClicked.connect(self.play_selected)
        self.search.textChanged.connect(self.refresh_table)
        self.volume_slider.valueChanged.connect(lambda v: self.audio.setVolume(v / 100))

        self.player.positionChanged.connect(self.update_position)
        self.player.durationChanged.connect(self.update_duration)
        self.player.playbackStateChanged.connect(lambda _s: self._refresh_play_state())
        self.player.mediaStatusChanged.connect(self.handle_media_status)

        self.position_slider.sliderPressed.connect(self._begin_seek)
        self.position_slider.sliderReleased.connect(self._end_seek)

        self.library_nav.clicked.connect(lambda: self._set_nav(self.library_nav))
        self.queue_nav.clicked.connect(lambda: self._set_nav(self.queue_nav))

    def _set_nav(self, selected):
        self.library_nav.setChecked(selected is self.library_nav)
        self.queue_nav.setChecked(selected is self.queue_nav)
        if selected is self.queue_nav:
            self._select_current_row()
            self.set_status("st_queue")
        else:
            self._status_from_player()

    # ------------------------------------------------------------------
    # status bar / LCD helpers
    # ------------------------------------------------------------------
    def set_status(self, key, **fmt):
        self._status = (key, fmt)
        self.status_msg.setText(t(key, **fmt))
        self.status_count.setText(t("st_count", n=len(self.tracks)))

    def _status_from_player(self):
        state = self.player.playbackState()
        if state == QMediaPlayer.PlaybackState.PlayingState:
            self.set_status("st_playing")
        elif state == QMediaPlayer.PlaybackState.PausedState:
            self.set_status("st_paused")
        elif self.current_path:
            self.set_status("st_stopped")
        else:
            self.set_status("st_ready")

    def _current_track(self):
        for track in self.tracks:
            if track["path"] == self.current_path:
                return track
        return None

    def _current_index(self):
        for i, track in enumerate(self.tracks):
            if track["path"] == self.current_path:
                return i
        return -1

    @staticmethod
    def _shown(value, unknown_key):
        return t(unknown_key) if value in OLD_UNKNOWN else value

    def _refresh_now_playing(self):
        track = self._current_track()
        if track:
            self.now_title.setText(track["title"])
            self.now_artist.setText(self._shown(track["artist"], "unknown_artist"))
        else:
            self.now_title.setText(t("nothing"))
            self.now_artist.setText(t("pick_song"))

    def _refresh_play_state(self):
        state = self.player.playbackState()
        playing = state == QMediaPlayer.PlaybackState.PlayingState
        paused = state == QMediaPlayer.PlaybackState.PausedState
        self.play_btn.setText("❚❚" if playing else "▶")
        self.visualizer.set_active(playing)
        if playing:
            self.lcd_status.setText("▶ " + t("lcd_play"))
        elif paused:
            self.lcd_status.setText("❚❚ " + t("lcd_pause"))
        else:
            self.lcd_status.setText("■ " + t("lcd_stop"))
        if self.queue_nav.isChecked():
            return
        self._status_from_player()

    # ------------------------------------------------------------------
    # library
    # ------------------------------------------------------------------
    def add_files(self):
        filt = (f"{t('dlg_audio')} ({' '.join('*' + e for e in AUDIO_EXTENSIONS)});;"
                f"{t('dlg_all')} (*.*)")
        paths, _ = QFileDialog.getOpenFileNames(self, t("dlg_add"), "", filt)
        self._add_paths(paths)

    def add_folder(self):
        folder = QFileDialog.getExistingDirectory(self, t("dlg_folder"))
        if not folder:
            return
        paths = [
            str(p) for p in Path(folder).rglob("*")
            if p.is_file() and p.suffix.lower() in AUDIO_EXTENSIONS
        ]
        self._add_paths(paths)

    def _add_paths(self, paths):
        known = {track["path"] for track in self.tracks}
        added = 0
        for path in paths:
            normalized = str(Path(path).resolve())
            if normalized in known:
                continue
            track = {"path": normalized, **read_metadata(normalized)}
            self.db.add_track(track)
            self.tracks.append(track)
            known.add(normalized)
            added += 1

        self.tracks.sort(key=lambda item: item["title"].lower())
        self.refresh_table()
        self.set_status("st_added", n=added)

    def refresh_table(self, *_):
        query = self.search.text().strip().lower()
        visible = [
            track for track in self.tracks
            if query in track["title"].lower()
            or query in track["artist"].lower()
            or query in track["album"].lower()
        ]

        self.table.setRowCount(len(visible))
        for row, track in enumerate(visible):
            playing = track["path"] == self.current_path
            values = [
                ("♪ " if playing else "") + track["title"],
                self._shown(track["artist"], "unknown_artist"),
                self._shown(track["album"], "unknown_album"),
                time_string(track["duration"]),
            ]
            for col, value in enumerate(values):
                item = QTableWidgetItem(value)
                item.setData(Qt.ItemDataRole.UserRole, track["path"])
                if col == 3:
                    item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row, col, item)

        has_rows = bool(visible)
        self.table.setVisible(has_rows)
        self.empty_label.setVisible(not has_rows)
        self.empty_label.setText(t("empty_library") if not self.tracks else t("no_match"))
        self.status_count.setText(t("st_count", n=len(self.tracks)))

    def _select_current_row(self):
        for row in range(self.table.rowCount()):
            item = self.table.item(row, 0)
            if item and item.data(Qt.ItemDataRole.UserRole) == self.current_path:
                self.table.selectRow(row)
                self.table.scrollToItem(item)
                return

    def remove_selected(self):
        row = self.table.currentRow()
        if row < 0:
            return
        item = self.table.item(row, 0)
        if not item:
            return
        path = item.data(Qt.ItemDataRole.UserRole)

        if path == self.current_path:
            self.player.stop()
            self.player.setSource(QUrl())
            self.current_path = None
            self._refresh_now_playing()

        self.db.remove_track(path)
        self.tracks = [track for track in self.tracks if track["path"] != path]
        self.refresh_table()
        self.set_status("st_removed")

    # ------------------------------------------------------------------
    # playback
    # ------------------------------------------------------------------
    def play_selected(self, row, _column):
        item = self.table.item(row, 0)
        if item:
            self.play_path(item.data(Qt.ItemDataRole.UserRole))

    def play_path(self, path):
        if not any(track["path"] == path for track in self.tracks):
            return
        self.current_path = path
        self.player.setSource(QUrl.fromLocalFile(path))
        self.player.play()
        self._refresh_now_playing()
        self.refresh_table()
        self._select_current_row()

    def play_index(self, index):
        if 0 <= index < len(self.tracks):
            self.play_path(self.tracks[index]["path"])

    def toggle_playback(self):
        state = self.player.playbackState()
        if state == QMediaPlayer.PlaybackState.PlayingState:
            self.player.pause()
        elif state == QMediaPlayer.PlaybackState.PausedState:
            self.player.play()
        elif self.current_path:
            self.player.play()
        elif self.tracks:
            self.play_index(0)

    def stop(self):
        self.player.stop()

    def next_track(self):
        if not self.tracks:
            return
        index = self._current_index()
        self.play_index(0 if index < 0 else (index + 1) % len(self.tracks))

    def previous_track(self):
        if not self.tracks:
            return
        index = self._current_index()
        self.play_index(0 if index < 0 else (index - 1) % len(self.tracks))

    def update_position(self, position):
        if not self.user_is_seeking:
            self.position_slider.setValue(position)
        self._update_time(position)

    def update_duration(self, duration):
        self.position_slider.setRange(0, duration)
        self._update_time(self.player.position())

    def _update_time(self, position):
        self.time_label.setText(
            f"{time_string(position // 1000)} / {time_string(self.player.duration() // 1000)}"
        )

    def _begin_seek(self):
        self.user_is_seeking = True

    def _end_seek(self):
        self.player.setPosition(self.position_slider.value())
        self.user_is_seeking = False

    def handle_media_status(self, status):
        if status == QMediaPlayer.MediaStatus.EndOfMedia:
            self.next_track()
        elif status == QMediaPlayer.MediaStatus.InvalidMedia:
            self.set_status("st_bad")
            QMessageBox.warning(self, t("err_title"), t("err_body"))

    # ------------------------------------------------------------------
    # misc
    # ------------------------------------------------------------------
    def show_about(self):
        QMessageBox.about(self, t("m_about").replace("…", ""), t("about_body"))

    def closeEvent(self, event):  # noqa: N802
        self.db.set_setting("volume", str(self.volume_slider.value()))
        super().closeEvent(event)
