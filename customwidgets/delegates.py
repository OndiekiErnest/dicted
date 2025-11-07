"""Custom view delegates."""

from PyQt6.QtWidgets import QWidget, QStyledItemDelegate, QStyleOptionViewItem
from PyQt6.QtCore import Qt, QModelIndex, QAbstractItemModel

from .listwidgets import ListEditWidget
from .lineedits import LineEdit
from .doublespinboxes import DoubleSpinBox
from .plaintextedits import PlainTextEdit
from .spinboxes import SpinBox
from .checkboxes import CheckBox


class TreeItemDelegate(QStyledItemDelegate):
    """Dict data type delegate"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def createEditor(
        self,
        parent: QWidget,
        option: QStyleOptionViewItem,
        index: QModelIndex,
    ) -> QWidget:
        """create an editor for each supported type"""

        value = index.data(Qt.ItemDataRole.EditRole)
        column = index.column()

        if column == 0:  # Key editing
            editor = LineEdit(parent)
            return editor

        # Value editing
        match value:
            case str():

                if "\n" in value or len(value) > 80:
                    editor = PlainTextEdit(parent)
                else:
                    editor = LineEdit(parent)
                return editor

            case bool():
                editor = CheckBox(parent)
                return editor

            case int():
                editor = SpinBox(parent)
                return editor

            case float():
                editor = DoubleSpinBox(parent)
                return editor

            case list() | tuple():
                editor = ListEditWidget(parent)
                return editor

            case _:
                return

    def setEditorData(self, editor: QWidget, index: QModelIndex):
        """set data to the editor"""

        value = index.data(Qt.ItemDataRole.EditRole)

        match editor:
            case ListEditWidget():
                editor.set_data(value)

            case CheckBox():
                editor.setChecked(value)

            case PlainTextEdit():
                editor.setPlainText(value)

            case LineEdit():
                editor.setText(value)

            case SpinBox() | DoubleSpinBox():
                editor.setValue(value)

            case _:
                return

    def setModelData(
        self, editor: QWidget, model: QAbstractItemModel, index: QModelIndex
    ):
        """set the edited data back to the model"""

        match editor:
            case ListEditWidget():
                model.setData(index, editor.get_data(), Qt.ItemDataRole.EditRole)

            case CheckBox():
                model.setData(index, editor.isChecked(), Qt.ItemDataRole.EditRole)

            case PlainTextEdit():
                model.setData(index, editor.toPlainText(), Qt.ItemDataRole.EditRole)

            case LineEdit():
                model.setData(index, editor.text(), Qt.ItemDataRole.EditRole)

            case SpinBox() | DoubleSpinBox():
                model.setData(index, editor.value(), Qt.ItemDataRole.EditRole)

            case _:
                return
