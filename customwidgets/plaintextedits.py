"""Custom QPlainTextEdit classes."""

from PyQt6.QtWidgets import QPlainTextEdit
from PyQt6.QtCore import Qt


class PlainTextEdit(QPlainTextEdit):
    """A custom QPlainTextEdit class for multline or long text"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setFrameStyle(QPlainTextEdit.Shape.NoFrame)
        self.setMinimumHeight(60)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
