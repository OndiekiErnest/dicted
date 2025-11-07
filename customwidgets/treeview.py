"""Custom QTreeView classes."""

from PyQt6.QtWidgets import QTreeView, QMenu, QMessageBox, QDialog
from PyQt6.QtCore import Qt, QModelIndex

from constants import DEFAULT_VALUES
from models import DictTreeModel
from utils import default_value

from .delegates import TreeItemDelegate
from .dialogs import AddKeyItemDialog
from .headerviews import EditableHeaderView


class DictTreeView(QTreeView):
    """A custom tree view with custom header, and drag and drop enabled"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setDragEnabled(True)
        self.setAcceptDrops(True)
        self.setDragDropMode(QTreeView.DragDropMode.InternalMove)
        self.setSelectionMode(QTreeView.SelectionMode.ExtendedSelection)
        self.setSelectionBehavior(QTreeView.SelectionBehavior.SelectRows)
        self.setEditTriggers(
            QTreeView.EditTrigger.DoubleClicked | QTreeView.EditTrigger.SelectedClicked
        )

        self.setHeader(EditableHeaderView(Qt.Orientation.Horizontal, self))

        delegate = TreeItemDelegate(self)
        self.setItemDelegate(delegate)

        self.edit_dialog = AddKeyItemDialog(self)
        self.edit_dialog.set_value_types(DEFAULT_VALUES.keys())
        self.edit_dialog.finished.connect(self.add_child)

    def setModel(self, model: DictTreeModel):
        return super().setModel(model)

    def add_child(self, rt_code: QDialog.DialogCode):
        if rt_code == QDialog.DialogCode.Rejected:
            return

        if indexes := self.selectedIndexes():
            index = indexes[-1]
        else:
            index = QModelIndex()  # root

        key, value_type = self.edit_dialog.values()
        # clear so the next time the key is empty and type is string
        self.edit_dialog.clear()

        value = default_value(value_type)
        if model := self.model():
            # assimes the model is DictTreeModel
            model.add_child(key, value, index)

    def remove_item(self):
        index = self.currentIndex()
        if index.isValid():
            reply = QMessageBox.question(self, "Confirm", "Delete selected item?")
            if reply == QMessageBox.StandardButton.Yes:
                if model := self.model():
                    model.remove_item(index)

    def contextMenuEvent(self, event):
        """custom context menu"""
        pos = event.pos()
        index = self.indexAt(pos)

        item = index.internalPointer()

        menu = QMenu(self)

        add_action = menu.addAction("Add")
        add_action.setEnabled(item is None or isinstance(item.value, dict))

        delete_action = menu.addAction("Delete")
        delete_action.setEnabled(item is not None)

        action = menu.exec(self.mapToGlobal(pos))

        if action is delete_action:
            self.remove_item()

        elif action is add_action:
            self.edit_dialog.open()

    def closeEvent(self, event):
        return super().closeEvent(event)
