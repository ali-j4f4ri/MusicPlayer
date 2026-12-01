"""Windows-95/98-era look with a pastel 'city pop' twist.

Grey bevelled panels, gradient title bars, an LCD-style display, and a
lilac desktop wallpaper behind it all.
"""

PALETTE = {
    "DESK":      "#B9A6E0",   # lilac desktop
    "FACE":      "#D4D0C8",   # classic window grey
    "LIGHT":     "#FFFFFF",
    "SHADOW":    "#808080",
    "DARK":      "#404040",
    "INK":       "#1B1233",
    "TITLE_A":   "#4B1F7A",   # title-bar gradient (deep violet ...
    "TITLE_B":   "#FF6FB5",   # ... to hot pink)
    "SEL":       "#4B1F7A",
    "LCD_BG":    "#0B1A24",
    "LCD_FG":    "#5CFFD8",
    "LCD_DIM":   "#2E8F7B",
    "PINK":      "#FF6FB5",
    "CYAN":      "#38D6E8",
}

FONT_STACK = (
    '"MS PGothic", "MS Gothic", "Noto Sans CJK JP", "Noto Sans Mono CJK JP", '
    '"Yu Gothic UI", "Meiryo", "Hiragino Kaku Gothic ProN", sans-serif'
)

_QSS = """
* {
    font-family: @FONT@;
    font-size: 12px;
    color: @INK@;
}

QMainWindow, QWidget#root { background: @DESK@; }
QWidget#sidebarBody, QWidget#panelBody { background: @FACE@; }

/* ---------- menu bar ---------- */
QMenuBar { background: @FACE@; border-bottom: 1px solid @SHADOW@; }
QMenuBar::item { padding: 4px 10px; background: transparent; }
QMenuBar::item:selected { background: @SEL@; color: white; }
QMenu {
    background: @FACE@;
    border: 2px solid; border-color: @LIGHT@ @DARK@ @DARK@ @LIGHT@;
    padding: 2px;
}
QMenu::item { padding: 4px 26px 4px 22px; }
QMenu::item:selected { background: @SEL@; color: white; }
QMenu::separator { height: 2px; background: @SHADOW@; margin: 3px 2px; }

/* ---------- panels ---------- */
QFrame#panel {
    background: @FACE@;
    border: 2px solid; border-color: @LIGHT@ @DARK@ @DARK@ @LIGHT@;
}
QLabel#titleBar {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                stop:0 @TITLE_A@, stop:1 @TITLE_B@);
    color: white;
    font-weight: bold;
    padding: 3px 8px;
}

/* ---------- text ---------- */
QLabel#brand      { font-size: 20px; font-weight: bold; color: @TITLE_A@; }
QLabel#tagline    { color: #5E4A86; font-size: 11px; }
QLabel#section    { color: @TITLE_A@; font-weight: bold; padding-top: 6px; }
QLabel#muted      { color: #5E4A86; }
QLabel#empty      { color: #5E4A86; font-size: 13px; }

/* ---------- buttons ---------- */
QPushButton {
    background: @FACE@;
    border: 2px solid; border-color: @LIGHT@ @DARK@ @DARK@ @LIGHT@;
    padding: 5px 12px;
    min-height: 18px;
}
QPushButton:hover   { background: #E2DEF3; }
QPushButton:pressed, QPushButton:checked {
    border-color: @DARK@ @LIGHT@ @LIGHT@ @DARK@;
    background: #C4C0CE;
    padding: 6px 11px 4px 13px;
}
QPushButton:focus   { outline: none; }
QPushButton#primary { font-weight: bold; background: #F7C3DD; }
QPushButton#primary:hover { background: #FFD3E8; }
QPushButton#transport { font-size: 13px; padding: 4px 6px; min-width: 44px; }
QPushButton#nav { text-align: left; padding: 6px 10px; }

/* ---------- LCD ---------- */
QFrame#lcd {
    background: @LCD_BG@;
    border: 2px solid; border-color: @DARK@ @LIGHT@ @LIGHT@ @DARK@;
}
QLabel#lcdTitle  { color: @LCD_FG@;  font-size: 15px; font-weight: bold; }
QLabel#lcdSub    { color: @LCD_DIM@; font-size: 12px; }
QLabel#lcdTime   { color: @LCD_FG@;  font-size: 22px; font-weight: bold;
                   font-family: "Courier New", "Noto Sans Mono CJK JP", monospace; }
QLabel#lcdStatus { color: @PINK@;    font-size: 11px; }

/* ---------- inputs ---------- */
QLineEdit {
    background: white;
    border: 2px solid; border-color: @DARK@ @LIGHT@ @LIGHT@ @DARK@;
    padding: 3px 6px;
    selection-background-color: @SEL@;
    selection-color: white;
}

/* ---------- table ---------- */
QTableWidget {
    background: white;
    alternate-background-color: #F1ECFA;
    border: 2px solid; border-color: @DARK@ @LIGHT@ @LIGHT@ @DARK@;
    selection-background-color: @SEL@;
    selection-color: white;
    outline: none;
}
QTableWidget::item { padding: 2px 6px; }
QTableWidget::item:selected { background: @SEL@; color: white; }
QHeaderView::section {
    background: @FACE@;
    border: 2px solid; border-color: @LIGHT@ @DARK@ @DARK@ @LIGHT@;
    padding: 3px 6px;
    font-weight: bold;
}

/* ---------- sliders ---------- */
QSlider::groove:horizontal {
    height: 6px;
    background: @LCD_BG@;
    border: 2px solid; border-color: @DARK@ @LIGHT@ @LIGHT@ @DARK@;
}
QSlider::sub-page:horizontal { background: @PINK@; margin: 1px; }
QSlider::handle:horizontal {
    background: @FACE@;
    border: 2px solid; border-color: @LIGHT@ @DARK@ @DARK@ @LIGHT@;
    width: 10px; margin: -8px 0;
}

/* ---------- scrollbars ---------- */
QScrollBar:vertical   { background: #E4E0F0; width: 16px; }
QScrollBar:horizontal { background: #E4E0F0; height: 16px; }
QScrollBar::handle:vertical, QScrollBar::handle:horizontal {
    background: @FACE@;
    border: 2px solid; border-color: @LIGHT@ @DARK@ @DARK@ @LIGHT@;
    min-height: 24px; min-width: 24px;
}
QScrollBar::add-line, QScrollBar::sub-line { height: 0; width: 0; }

/* ---------- status bar & dialogs ---------- */
QStatusBar { background: @FACE@; }
QStatusBar::item { border: none; }
QStatusBar QLabel {
    border: 1px solid; border-color: @SHADOW@ @LIGHT@ @LIGHT@ @SHADOW@;
    padding: 2px 8px;
}
QMessageBox, QDialog { background: @FACE@; }
"""


def build_style() -> str:
    qss = _QSS.replace("@FONT@", FONT_STACK)
    for key, value in PALETTE.items():
        qss = qss.replace(f"@{key}@", value)
    return qss
