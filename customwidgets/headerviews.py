"""Custom PyQt6 QHeaderView"""

from PyQt6.QtWidgets import QHeaderView
from PyQt6.QtCore import Qt

from .lineedits import LineEdit


class EditableHeaderView(QHeaderView):
    """editable header view that resizes to contents"""

    def __init__(self, orientation, *args, **kwargs):
        super().__init__(orientation, *args, **kwargs)
        self.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        self.setSectionsClickable(True)

        # make title bold
        font = self.font()
        font.setBold(True)
        self.setFont(font)

        self.sectionDoubleClicked.connect(self.edit_header)

    def edit_header(self, index: int):
        """edit header at index"""
        ax = self.sectionViewportPosition(index)
        width = self.sectionSize(index)
        editor = LineEdit(self.viewport())

        if self.orientation() == Qt.Orientation.Horizontal:
            editor.setGeometry(ax, 0, width, self.height())
        else:
            editor.setGeometry(0, ax, self.width(), width)

        if model := self.model():
            text = model.headerData(index, self.orientation(), Qt.ItemDataRole.EditRole)
            editor.setText(text)
            editor.selectAll()

        def commit():
            new_text = editor.text()
            if model := self.model():
                model.setHeaderData(index, self.orientation(), new_text)
            editor.deleteLater()

        editor.returnPressed.connect(commit)
        editor.editingFinished.connect(commit)

        editor.show()
        editor.setFocus()
