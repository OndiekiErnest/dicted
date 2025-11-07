"""Custom QCheckBox classes."""

from PyQt6.QtWidgets import QCheckBox


class CheckBox(QCheckBox):
    """custom checkbox whose text may be True or False"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.setAutoFillBackground(True)
        self.setText("False")  # default

        self.toggled.connect(self.set_text)

    def setChecked(self, checked: bool):
        self.set_text(checked)
        return super().setChecked(checked)

    def set_text(self, checked: bool):
        ct = "True" if checked else "False"
        self.setText(ct)
