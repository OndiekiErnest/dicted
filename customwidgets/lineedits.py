"""Custom QLineEdit classes."""

from PyQt6.QtWidgets import QLineEdit


class LineEdit(QLineEdit):
    """A custom QLineEdit class for single-line text"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setFrame(False)
