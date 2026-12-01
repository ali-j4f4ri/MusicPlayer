import sys
from pathlib import Path
from PySide6.QtGui import QIcon

from PySide6.QtWidgets import QApplication

from ui.main_window import MainWindow
from ui.theme import build_style


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("HEISEI WAVE")
    icon_path = Path(__file__).parent / "assets" / "mascot.png"
    icon = QIcon(str(icon_path))
    app.setStyle("Fusion")     
    app.setStyleSheet(build_style())
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
