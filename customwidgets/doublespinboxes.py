"""Custom QDoubleSpinBox classes."""

from PyQt6.QtWidgets import QDoubleSpinBox


class DoubleSpinBox(QDoubleSpinBox):
    """A custom QDoubleSpinBox class for decimal numbers"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setFrame(False)
        self.setRange(-1e9, 1e9)
        self.setDecimals(6)
