"""Custom QWidget classes."""

from PyQt6.QtWidgets import QDialog, QListWidget, QListWidgetItem, QMenu
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QKeyEvent

from .dialogs import AddListItemDialog


class ListEditWidget(QListWidget):
    """List data type editor"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setMinimumSize(200, 200)

        self.setDragEnabled(True)
        self.setDragDropMode(QListWidget.DragDropMode.InternalMove)
        self.setSelectionMode(QListWidget.SelectionMode.ExtendedSelection)

        self.edit_dialog = AddListItemDialog(self)
        self.edit_dialog.finished.connect(self.insert_item)

    def set_data(self, data: list):
        self.clear()
        for item in data:
            it = QListWidgetItem()
            it.setData(Qt.ItemDataRole.DisplayRole, item)
            it.setData(Qt.ItemDataRole.EditRole, item)
            it.setFlags(it.flags() | Qt.ItemFlag.ItemIsEditable)

            self.addItem(it)

    def get_data(self) -> list:
        return [
            self.item(i).data(Qt.ItemDataRole.DisplayRole) for i in range(self.count())
        ]

    def insert_item(self, rt_code: int):
        """insert new item at the last selected index or end"""
        if rt_code == QDialog.DialogCode.Rejected:
            return

        index = self.currentIndex()

        if (value := self.edit_dialog.values()) is not None:
            it = QListWidgetItem()
            it.setData(Qt.ItemDataRole.DisplayRole, value)
            it.setData(Qt.ItemDataRole.EditRole, value)
            it.setFlags(it.flags() | Qt.ItemFlag.ItemIsEditable)

            self.insertItem(index.row(), it)

    def remove_selected(self):
        for item in self.selectedItems():
            row = self.row(item)
            self.takeItem(row)

    def keyPressEvent(self, event: QKeyEvent):
        match event.key():
            case Qt.Key.Key_Delete:
                self.remove_selected()

            case Qt.Key.Key_Insert:
                self.edit_dialog.open()

            case _:
                pass

        return super().keyPressEvent(event)

    def contextMenuEvent(self, event):
        pos = event.pos()
        index = self.indexAt(pos)

        menu = QMenu(self)
        insert_action = menu.addAction("Insert")
        delete_action = menu.addAction("Delete")
        delete_action.setEnabled(index.isValid())

        action = menu.exec(self.mapToGlobal(pos))

        if action is insert_action:
            self.edit_dialog.open()

        elif action is delete_action:
            self.remove_selected()

        event.accept()
