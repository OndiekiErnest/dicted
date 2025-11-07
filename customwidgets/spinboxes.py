"""Custom QSpinBox classes."""

from PyQt6.QtWidgets import QSpinBox


class SpinBox(QSpinBox):
    """A custom QSpinBox class for whole numbers"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setFrame(False)
        self.setRange(-1_000_000_000, 1_000_000_000)
