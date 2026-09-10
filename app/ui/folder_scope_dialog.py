from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFileIconProvider,
    QHBoxLayout,
    QLabel,
    QRadioButton,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)


class FolderScopeDialog(QDialog):
    # Selector de carpetas para definir el alcance del escaneo.

    def __init__(self, root: Path, parent=None):
        super().__init__(parent)
        self.root = root
        self.folder_icon = QFileIconProvider().icon(QFileIconProvider.IconType.Folder)
        self.setWindowTitle("¿Qué quieres escanear?")
        self.resize(680, 600)
        self.setModal(True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(22, 20, 22, 18)
        layout.setSpacing(12)

        title = QLabel("Selecciona el alcance del escaneo")
        title.setStyleSheet("font-size: 20px; font-weight: 700;")
        layout.addWidget(title)

        subtitle = QLabel(
            "Puedes escanear toda la carpeta o elegir solo algunas carpetas. "
            "Despliega una carpeta para seleccionar sus subcarpetas."
        )
        subtitle.setWordWrap(True)
        subtitle.setStyleSheet("color: #8e9bb3;")
        layout.addWidget(subtitle)

        self.all_radio = QRadioButton("Escanear todo")
        self.selected_radio = QRadioButton("Seleccionar carpetas")
        self.all_radio.setChecked(True)

        modes = QHBoxLayout()
        modes.addWidget(self.all_radio)
        modes.addWidget(self.selected_radio)
        modes.addStretch()
        layout.addLayout(modes)

        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Carpetas", "Ruta"])
        self.tree.setColumnWidth(0, 310)
        self.tree.setSelectionMode(
            QTreeWidget.SelectionMode.SingleSelection
        )
        self.tree.itemExpanded.connect(self._load_children)
        self.tree.itemChanged.connect(self._item_changed)
        layout.addWidget(self.tree, 1)

        self.summary = QLabel("Se escaneará toda la carpeta.")
        self.summary.setStyleSheet("color: #8e9bb3;")
        layout.addWidget(self.summary)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Cancel
            | QDialogButtonBox.StandardButton.Ok
        )
        buttons.accepted.connect(self._accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)

        self._populate_root()
        self._set_tree_enabled(False)

        self.all_radio.toggled.connect(self._mode_changed)
        self.selected_radio.toggled.connect(self._mode_changed)

    def _populate_root(self):
        # Carga la carpeta raíz como primer nodo del árbol.
        self.tree.clear()

        root_item = QTreeWidgetItem(
            self.tree,
            [self.root.name or str(self.root), str(self.root)],
        )
        root_item.setData(0, Qt.ItemDataRole.UserRole, str(self.root))
        root_item.setIcon(0, self.folder_icon)
        root_item.setFlags(
            root_item.flags()
            | Qt.ItemFlag.ItemIsUserCheckable
        )
        root_item.setCheckState(0, Qt.CheckState.Checked)
        root_item.setChildIndicatorPolicy(
            QTreeWidgetItem.ChildIndicatorPolicy.ShowIndicator
        )

    def _set_tree_enabled(self, enabled: bool):
        self.tree.setEnabled(enabled)
        self.summary.setEnabled(enabled)

    def _mode_changed(self):
        selected_mode = self.selected_radio.isChecked()
        self._set_tree_enabled(selected_mode)

        if selected_mode:
            self._update_summary()
        else:
            self.summary.setText("Se escaneará toda la carpeta.")

    def _load_children(self, item):
        # Carga subcarpetas solo cuando el usuario expande un nodo.
        if item.data(0, Qt.ItemDataRole.UserRole + 1):
            return

        path = Path(item.data(0, Qt.ItemDataRole.UserRole))
        item.takeChildren()

        try:
            directories = sorted(
                (
                    child
                    for child in path.iterdir()
                    if child.is_dir()
                    and not child.is_symlink()
                ),
                key=lambda child: child.name.lower(),
            )
        except (OSError, PermissionError):
            directories = []

        current_state = item.checkState(0)

        for directory in directories:
            child = QTreeWidgetItem(
                item,
                [directory.name, str(directory)],
            )
            child.setData(
                0,
                Qt.ItemDataRole.UserRole,
                str(directory),
            )
            child.setIcon(0, self.folder_icon)
            child.setFlags(
                child.flags()
                | Qt.ItemFlag.ItemIsUserCheckable
            )
            child.setCheckState(0, current_state)

            try:
                has_subdirs = any(
                    p.is_dir() and not p.is_symlink()
                    for p in directory.iterdir()
                )
            except (OSError, PermissionError):
                has_subdirs = False

            if has_subdirs:
                child.setChildIndicatorPolicy(
                    QTreeWidgetItem.ChildIndicatorPolicy.ShowIndicator
                )

        item.setData(0, Qt.ItemDataRole.UserRole + 1, True)

    def _item_changed(self, item, column):
        # Propaga el estado seleccionado y actualiza los padres.
        if column != 0:
            return

        state = item.checkState(0)

        self.tree.blockSignals(True)
        try:
            self._set_loaded_children(item, state)
            self._update_parents(item)
        finally:
            self.tree.blockSignals(False)

        self._update_summary()

    def _set_loaded_children(self, item, state):
        for index in range(item.childCount()):
            child = item.child(index)
            child.setCheckState(0, state)
            self._set_loaded_children(child, state)

    def _update_parents(self, item):
        parent = item.parent()

        while parent is not None:
            states = [
                parent.child(i).checkState(0)
                for i in range(parent.childCount())
            ]

            if all(state == Qt.CheckState.Checked for state in states):
                parent.setCheckState(0, Qt.CheckState.Checked)
            elif all(state == Qt.CheckState.Unchecked for state in states):
                parent.setCheckState(0, Qt.CheckState.Unchecked)
            else:
                parent.setCheckState(0, Qt.CheckState.PartiallyChecked)

            item = parent
            parent = parent.parent()

    def _selected_roots(self):
        # Obtiene las carpetas efectivamente seleccionadas para el escaneo.
        root_item = self.tree.topLevelItem(0)
        if root_item is None:
            return []

        result = []

        def walk(item, inherited=False):
            state = item.checkState(0)
            path = Path(item.data(0, Qt.ItemDataRole.UserRole))

            if state == Qt.CheckState.Checked:
                result.append(path)
                return

            if state == Qt.CheckState.PartiallyChecked:
                for index in range(item.childCount()):
                    walk(item.child(index))

        walk(root_item)
   
        unique = []
        seen = set()

        for path in result:
            resolved = path.resolve()
            if resolved not in seen:
                seen.add(resolved)
                unique.append(path)

        return unique

    def _update_summary(self):
        selected = self._selected_roots()

        if not selected:
            self.summary.setText(
                "No hay carpetas seleccionadas. Selecciona al menos una."
            )
            return

        if len(selected) == 1 and selected[0].resolve() == self.root.resolve():
            self.summary.setText(
                "Se escaneará toda la carpeta y su contenido."
            )
            return

        names = ", ".join(path.name for path in selected[:5])
        if len(selected) > 5:
            names += f" y {len(selected) - 5:,} más"

        self.summary.setText(
            f"Se escanearán {len(selected):,} carpetas: {names}"
        )

    def _accept(self):
        # Valida la selección antes de cerrar el diálogo.
        if self.all_radio.isChecked():
            self.selected_roots = [self.root]
            self.accept()
            return

        selected = self._selected_roots()

        if not selected:
            self.summary.setText(
                "Selecciona al menos una carpeta para continuar."
            )
            return

        self.selected_roots = selected
        self.accept()

    def get_scan_roots(self):
        return getattr(self, "selected_roots", [])
