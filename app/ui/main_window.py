from pathlib import Path

from PySide6.QtCore import QThread, Qt
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QDialog,
    QFrame,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
    QApplication,
)

from app.services.duplicates import find_duplicates
from app.services.organizer import build_plan, cleanup_empty_dirs, execute_plan
from app.services.scanner import Scanner
from app.ui.folder_scope_dialog import FolderScopeDialog
from app.ui.styles import DARK, LIGHT


class MainWindow(QMainWindow):
    # Ventana principal y coordinación de las operaciones de OrganizeD.
    def __init__(self, base_dir: Path):
        super().__init__()

        self.base_dir = base_dir
        self.files = []
        self.duplicate_groups = []
        self.root = None
        self.scan_roots = []

        self.scan_thread = None
        self.scan_worker = None
        self.duplicate_thread = None
        self.duplicate_worker = None

        self.theme = "dark"

        self.setWindowTitle("OrganizeD")
        self.resize(1320, 820)
        self.setMinimumSize(1050, 680)
        self.setWindowIcon(QIcon(str(self.base_dir / "assets" / "OrganizeD.ico")))
        self.setStyleSheet(DARK)

        self._build()

    def _build(self):
        # Construye la interfaz y conecta sus acciones.
        central = QWidget()
        layout = QVBoxLayout(central)
        layout.setContentsMargins(30, 26, 30, 24)
        layout.setSpacing(18)

        header = QHBoxLayout()

        brand = QHBoxLayout()
        brand.setSpacing(12)

        logo = QLabel()
        pixmap = QPixmap(str(self.base_dir / "assets" / "logo.png"))

        if not pixmap.isNull():
            logo.setPixmap(
                pixmap.scaled(
                    54,
                    54,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )

        logo.setFixedSize(58, 58)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title_box = QVBoxLayout()
        title_box.setSpacing(2)

        title = QLabel("OrganizeD")
        title.setObjectName("title")

        subtitle = QLabel(
            "Organiza y recupera espacio."
        )
        subtitle.setObjectName("subtitle")

        title_box.addWidget(title)
        title_box.addWidget(subtitle)

        brand.addWidget(logo)
        brand.addLayout(title_box)

        header.addLayout(brand)
        header.addStretch()

        self.theme_button = QPushButton("☼  Tema")
        self.theme_button.clicked.connect(self.toggle_theme)
        header.addWidget(self.theme_button)

        layout.addLayout(header)

        toolbar = QFrame()
        toolbar.setObjectName("card")

        toolbar_layout = QHBoxLayout(toolbar)
        toolbar_layout.setContentsMargins(14, 12, 14, 12)

        self.path_input = QLineEdit()
        self.path_input.setPlaceholderText(
            "Selecciona una carpeta para analizar…"
        )
        self.path_input.setReadOnly(True)

        choose = QPushButton("Seleccionar carpeta")
        choose.clicked.connect(self.choose_folder)

        self.scan_button = QPushButton("Escanear")
        self.scan_button.setObjectName("primary")
        self.scan_button.clicked.connect(self.start_scan)
        self.scan_button.setEnabled(False)

        toolbar_layout.addWidget(self.path_input, 1)
        toolbar_layout.addWidget(choose)
        toolbar_layout.addWidget(self.scan_button)

        layout.addWidget(toolbar)

        metrics = QHBoxLayout()
        self.metric_files = self.create_metric(metrics, "ARCHIVOS")
        self.metric_space = self.create_metric(metrics, "ESPACIO USADO")
        self.metric_recover = self.create_metric(metrics, "RECUPERABLE")
        layout.addLayout(metrics)

        actions = QHBoxLayout()

        self.organize_button = QPushButton("Organizar por tipo")
        self.organize_button.setObjectName("primary")
        self.organize_button.clicked.connect(self.organize)
        self.organize_button.setEnabled(False)

        self.duplicate_button = QPushButton("Limpiar duplicados")
        self.duplicate_button.setObjectName("danger")
        self.duplicate_button.clicked.connect(self.clean_duplicates)
        self.duplicate_button.setEnabled(False)

        self.status = QLabel("Selecciona una carpeta para comenzar.")
        self.status.setObjectName("subtitle")

        actions.addWidget(self.organize_button)
        actions.addWidget(self.duplicate_button)
        actions.addStretch()
        actions.addWidget(self.status)

        layout.addLayout(actions)

        self.progress = QProgressBar()
        self.progress.setRange(0, 0)
        self.progress.hide()
        layout.addWidget(self.progress)

        table_card = QFrame()
        table_card.setObjectName("card")

        table_layout = QVBoxLayout(table_card)
        table_layout.setContentsMargins(12, 12, 12, 12)

        self.search = QLineEdit()
        self.search.setPlaceholderText(
            "Filtrar archivos por nombre, extensión, tipo o ruta…"
        )
        self.search.textChanged.connect(self.filter_table)
        table_layout.addWidget(self.search)

        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(
            ["Archivo", "Tipo", "Tamaño", "Ruta"]
        )
        self.table.setSortingEnabled(True)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(
            QTableWidget.SelectionBehavior.SelectRows
        )
        self.table.setEditTriggers(
            QTableWidget.EditTrigger.NoEditTriggers
        )
        self.table.verticalHeader().setVisible(False)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(
            0, QHeaderView.ResizeMode.Stretch
        )
        header.setSectionResizeMode(
            1, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
        )
        header.setSectionResizeMode(
            3, QHeaderView.ResizeMode.Stretch
        )

        table_layout.addWidget(self.table)
        layout.addWidget(table_card, 1)

        self.setCentralWidget(central)

    def create_metric(self, layout, label):
        card = QFrame()
        card.setObjectName("card")

        box = QVBoxLayout(card)
        box.setContentsMargins(18, 15, 18, 15)

        title = QLabel(label)
        title.setObjectName("metricTitle")

        value = QLabel("—")
        value.setObjectName("metricValue")

        box.addWidget(title)
        box.addWidget(value)

        layout.addWidget(card, 1)

        return value

    def choose_folder(self):
        # Permite seleccionar la carpeta raíz que se analizará.
        folder = QFileDialog.getExistingDirectory(
            self,
            "Seleccionar carpeta",
        )

        if not folder:
            return

        self.root = Path(folder)
        self.path_input.setText(str(self.root))

        scope = FolderScopeDialog(self.root, self)
        if scope.exec() != QDialog.DialogCode.Accepted:
            self.scan_button.setEnabled(True)
            self.status.setText(
                "Carpeta seleccionada. Puedes elegir el alcance del escaneo."
            )
            return

        self.scan_roots = scope.get_scan_roots()
        self.scan_button.setEnabled(bool(self.scan_roots))

        if self.scan_roots:
            self.start_scan()

    def start_scan(self):
        # Abre el selector de alcance y lanza el escaneo en segundo plano.
        if not self.root:
            return

        if not self.scan_roots:
            self.scan_roots = [self.root]

        if self.scan_thread and self.scan_thread.isRunning():
            return

        self.files = []
        self.duplicate_groups = []

        self.table.setRowCount(0)
        self.metric_files.setText("0")
        self.metric_space.setText("0 B")
        self.metric_recover.setText("0 B")

        self.progress.show()
        self.scan_button.setEnabled(False)
        self.organize_button.setEnabled(False)
        self.duplicate_button.setEnabled(False)

        if len(self.scan_roots) == 1 and self.scan_roots[0].resolve() == self.root.resolve():
            scope_text = "toda la carpeta"
        else:
            scope_text = f"{len(self.scan_roots):,} carpetas seleccionadas"

        self.status.setText(f"Escaneando {scope_text}…")

        self.scan_thread = QThread()
        self.scan_worker = Scanner(self.scan_roots)
        self.scan_worker.moveToThread(self.scan_thread)

        self.scan_thread.started.connect(self.scan_worker.run)
        self.scan_worker.progress.connect(self.scan_progress)
        self.scan_worker.finished.connect(self.scan_finished)
        self.scan_worker.failed.connect(self.scan_failed)

        self.scan_worker.finished.connect(self.scan_thread.quit)
        self.scan_worker.failed.connect(self.scan_thread.quit)
        self.scan_thread.finished.connect(self.scan_thread_finished)

        self.scan_thread.start()

    def scan_progress(self, count, path):
        self.status.setText(
            f"Escaneando {count:,} archivos…"
        )

    def scan_finished(self, files):
        # Actualiza la interfaz con los resultados y comienza la detección de duplicados.
        self.files = files

        self.progress.hide()
        self.scan_button.setEnabled(True)
        self.organize_button.setEnabled(bool(files))
        self.duplicate_button.setEnabled(False)

        self.populate_table(files)
        self.update_metrics()

        self.status.setText(
            f"Escaneo terminado · {len(files):,} archivos · "
            "verificando duplicados…"
        )

        self.compute_duplicates_async()

    def scan_failed(self, message):
        self.progress.hide()
        self.scan_button.setEnabled(True)
        self.status.setText("El escaneo terminó con un error.")

        QMessageBox.critical(
            self,
            "Error de escaneo",
            message,
        )

    def scan_thread_finished(self):
        self.scan_worker = None
        self.scan_thread = None

    def populate_table(self, files):
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(files))

        for row, file in enumerate(files):
            name = QTableWidgetItem(file.name)
            kind = QTableWidgetItem(file.file_type)

            size = QTableWidgetItem(
                self.format_bytes(file.size)
            )
            size.setData(
                Qt.ItemDataRole.UserRole,
                file.size,
            )

            path = QTableWidgetItem(str(file.path))

            self.table.setItem(row, 0, name)
            self.table.setItem(row, 1, kind)
            self.table.setItem(row, 2, size)
            self.table.setItem(row, 3, path)

        self.table.setSortingEnabled(True)

    def filter_table(self, text):
        query = text.strip().lower()

        for row in range(self.table.rowCount()):
            if not query:
                self.table.setRowHidden(row, False)
                continue

            visible = any(
                query in (
                    self.table.item(row, column).text().lower()
                    if self.table.item(row, column)
                    else ""
                )
                for column in range(4)
            )

            self.table.setRowHidden(row, not visible)

    def update_metrics(self):
        total = sum(file.size for file in self.files)

        recoverable = sum(
            (len(group) - 1) * group[0].size
            for group in self.duplicate_groups
            if group
        )

        self.metric_files.setText(
            f"{len(self.files):,}"
        )
        self.metric_space.setText(
            self.format_bytes(total)
        )
        self.metric_recover.setText(
            self.format_bytes(recoverable)
        )

    def compute_duplicates_async(self):
        # Ejecuta la detección de duplicados fuera del hilo de la interfaz.
        if not self.files:
            self.duplicate_groups = []
            self.update_metrics()
            self.duplicate_button.setEnabled(False)
            self.status.setText("No hay archivos para verificar.")
            return

        if (
            self.duplicate_thread
            and self.duplicate_thread.isRunning()
        ):
            return

        self.duplicate_thread = QThread()

        class DuplicateWorker:
            def run(self):
                return find_duplicates(self.files)
 
        from PySide6.QtCore import QObject, Signal

        class Worker(QObject):
            finished = Signal(object)
            failed = Signal(str)

            def __init__(self, files):
                super().__init__()
                self.files = files

            def run(self):
                try:
                    self.finished.emit(find_duplicates(self.files))
                except Exception as exc:
                    self.failed.emit(str(exc))

        self.duplicate_worker = Worker(self.files)
        self.duplicate_worker.moveToThread(self.duplicate_thread)

        self.duplicate_thread.started.connect(
            self.duplicate_worker.run
        )
        self.duplicate_worker.finished.connect(
            self.duplicates_finished
        )
        self.duplicate_worker.failed.connect(
            self.duplicates_failed
        )

        self.duplicate_worker.finished.connect(
            self.duplicate_thread.quit
        )
        self.duplicate_worker.failed.connect(
            self.duplicate_thread.quit
        )
        self.duplicate_thread.finished.connect(
            self.duplicate_thread_finished
        )

        self.duplicate_thread.start()

    def duplicates_finished(self, groups):
        self.duplicate_groups = groups

        self.update_metrics()
        self.duplicate_button.setEnabled(bool(groups))

        if groups:
            recoverable = sum(
                (len(group) - 1) * group[0].size
                for group in groups
            )

            self.status.setText(
                f"{len(groups):,} archivos duplicados · "
                f"{self.format_bytes(recoverable)} recuperables"
            )
        else:
            self.status.setText(
                "No se encontraron duplicados exactos."
            )

    def duplicates_failed(self, message):
        self.duplicate_groups = []
        self.update_metrics()
        self.duplicate_button.setEnabled(False)

        QMessageBox.critical(
            self,
            "Error al verificar duplicados",
            message,
        )

    def duplicate_thread_finished(self):
        self.duplicate_worker = None
        self.duplicate_thread = None

    def organize(self):
        # Mueve los archivos a sus categorías y limpia carpetas vacías.
        if not self.files or not self.root:
            return

        plan = build_plan(self.files, self.root)

        if not plan:
            QMessageBox.information(
                self,
                "Organizar",
                "Los archivos ya están organizados por tipo.",
            )
            return

        preview_lines = "\n".join(
            f"• {source.name}  →  {destination.parent.name}/"
            for source, destination in plan[:12]
        )

        if len(plan) > 12:
            preview_lines += (
                f"\n… y {len(plan) - 12:,} archivos más."
            )

        reply = QMessageBox.question(
            self,
            "Organizar por tipo",
            f"Se moverán {len(plan):,} archivos:\n\n"
            f"{preview_lines}\n\n"
            "¿Continuar?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        self.organize_button.setEnabled(False)

        moved, failed = execute_plan(plan)

        empty_removed = cleanup_empty_dirs(self.root)

        self.organize_button.setEnabled(True)

        if failed:
            QMessageBox.warning(
                self,
                "Organización terminada",
                f"Movidos correctamente: {len(moved):,}\n"
                f"Carpetas eliminadas: {len(empty_removed):,}\n"
                f"No se pudieron mover: {len(failed):,}",
            )
        else:
            QMessageBox.information(
                self,
                "Organización terminada",
                f"{len(moved):,} archivos organizados correctamente.\n"
                f"{len(empty_removed):,} carpetas eliminadas.",
            )

        self.scan_roots = [self.root]
        self.start_scan()

    def clean_duplicates(self):
        # Envía a la Papelera los duplicados, conservando uno por grupo.
        if not self.duplicate_groups:
            QMessageBox.information(
                self,
                "Duplicados",
                "No hay duplicados exactos para limpiar.",
            )
            return

        duplicates = [
            file
            for group in self.duplicate_groups
            for file in group[1:]
        ]

        recoverable = sum(
            file.size
            for file in duplicates
        )

        reply = QMessageBox.warning(
            self,
            "Limpiar duplicados",
            f"Se enviarán {len(duplicates):,} archivos duplicados "
            "a la Papelera de reciclaje.\n\n"
            f"Espacio recuperable: {self.format_bytes(recoverable)}\n\n"
            "Se conservará un archivo de cada grupo.\n\n"
            "¿Continuar?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        try:
            from send2trash import send2trash
        except ImportError:
            QMessageBox.critical(
                self,
                "Dependencia faltante",
                "Instala las dependencias con:\n"
                "pip install -r requirements.txt",
            )
            return

        removed = 0
        failed = []

        for group in self.duplicate_groups:
            for file in group[1:]:
                try:
                    send2trash(str(file.path))
                    removed += 1
                except Exception as exc:
                    failed.append((file.path, str(exc)))

        message = (
            f"Duplicados enviados a la Papelera: {removed:,}"
        )

        if failed:
            message += (
                f"\nNo se pudieron procesar: {len(failed):,}"
            )

        QMessageBox.information(
            self,
            "Limpieza terminada",
            message,
        )

        self.start_scan()

    def toggle_theme(self):
        self.theme = (
            "light"
            if self.theme == "dark"
            else "dark"
        )

        self.setStyleSheet(
            LIGHT if self.theme == "light" else DARK
        )

    @staticmethod
    def format_bytes(value):
        value = float(value)
        units = ("B", "KB", "MB", "GB", "TB", "PB")

        for unit in units:
            if value < 1024 or unit == units[-1]:
                if unit == "B":
                    return f"{int(value):,} {unit}"

                return f"{value:,.1f} {unit}"

            value /= 1024

        return "0 B"
