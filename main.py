import sys
from pathlib import Path

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QApplication

from app.ui.main_window import MainWindow



# Directorio raíz de la aplicación
BASE_DIR = Path(__file__).resolve().parent


if __name__ == "__main__":
    # Inicializa Qt y configura la ventana principal.

    app = QApplication(sys.argv)


    app.setApplicationName("OrganizeD")
    app.setApplicationDisplayName("OrganizeD")


    app.setWindowIcon(
        QIcon(str(BASE_DIR / "assets" / "OrganizeD.ico"))
    )


    window = MainWindow(BASE_DIR)
    window.show()

 
    sys.exit(app.exec())