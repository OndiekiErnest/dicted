"""Custom QDialog widgets."""

from typing import Iterable

from PyQt6.QtWidgets import QDialog, QDialogButtonBox, QComboBox, QVBoxLayout
from PyQt6.QtCore import Qt

from utils import clear_layout, layout_first_widget

from .doublespinboxes import DoubleSpinBox
from .plaintextedits import PlainTextEdit
from .spinboxes import SpinBox
from .lineedits import LineEdit
from .checkboxes import CheckBox


LIST_VALUES = {
    "String": PlainTextEdit,
    "Integer": SpinBox,
    "Decimal": DoubleSpinBox,
    "True/False": CheckBox,
}


class Dialog(QDialog):
    """Custom QDialog class"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setMinimumSize(500, 250)


class AddKeyItemDialog(Dialog):
    """Dialog to add new item with a key"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setWindowTitle("Add Key Item")

        mlayout = QVBoxLayout(self)

        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.okay_clicked)
        button_box.rejected.connect(self.reject)

        self.key_input = LineEdit()
        self.key_input.setPlaceholderText("Key")
        self.key_input.setToolTip("Value key")

        self.value_types = QComboBox()
        self.value_types.setToolTip("Value Type")

        mlayout.addWidget(self.key_input)
        mlayout.addWidget(self.value_types)

        mlayout.addWidget(button_box, alignment=Qt.AlignmentFlag.AlignRight)

    def set_value_types(self, types: Iterable[str], current: str | None = None):
        """add value types to drop down"""
        self.value_types.clear()
        self.value_types.addItems(types)

        if current:
            self.value_types.setCurrentText(current)

    def values(self):
        """get the current values"""
        return self.key_input.text().strip(), self.value_types.currentText()

    def okay_clicked(self):
        """validate values"""
        if self.key_input.text().strip():
            self.accept()

    def clear(self):
        self.value_types.setCurrentIndex(0)  # String
        self.key_input.clear()


class AddListItemDialog(Dialog):
    """Dialog to add new item to a list"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setWindowTitle("Add List Item")

        mlayout = QVBoxLayout(self)
        mlayout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignHCenter)

        self.ilayout = QVBoxLayout()
        self.ilayout.setContentsMargins(0, 0, 0, 0)

        button_box = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel
        )
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)

        self.value_types = QComboBox()
        self.value_types.currentTextChanged.connect(self.switch_value_input)
        self.value_types.setToolTip("Value Type")

        mlayout.addWidget(self.value_types, stretch=0)
        mlayout.addLayout(self.ilayout, stretch=1)

        mlayout.addWidget(
            button_box,
            alignment=Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignBottom,
        )

        self.set_value_types(LIST_VALUES.keys())

    def switch_value_input(self, for_type: str):
        """create input widget for the current type"""

        clear_layout(self.ilayout)
        if widget_cls := LIST_VALUES.get(for_type):
            widget = widget_cls()
            self.ilayout.addWidget(widget)

    def set_value_types(self, types: Iterable[str], current: str | None = None):
        """add value types to drop down"""
        self.value_types.clear()
        self.value_types.addItems(types)

        if current:
            self.value_types.setCurrentText(current)

    def value_input(self):
        """get the current input widget"""
        # layout has only 1 item
        return layout_first_widget(self.ilayout)

    def values(self):
        """get the current values"""
        # get value for either str, number, or bool
        if (widget := self.value_input()) is not None:
            match widget:
                case PlainTextEdit():
                    return widget.toPlainText().strip()

                case SpinBox() | DoubleSpinBox():
                    return widget.value()

                case CheckBox():
                    return widget.isChecked()
                case _:
                    pass
