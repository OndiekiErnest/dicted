"""Main app logic."""

from customwidgets.treeview import DictTreeView
from models import tree_model


STYLE = """
QWidget {font-size: 24px;}
"""


class MainApp(DictTreeView):
    """Main app class"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.setWindowTitle("Dict Editor")
        self.setMinimumSize(600, 900)

        # add model
        self.setModel(tree_model)


def cleanup():
    """save and cleanup tasks"""
    tree_model.to_json()


if __name__ == "__main__":
    import sys
    from PyQt6.QtWidgets import QApplication

    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)
    app.setStyle("Fusion")

    # cleanup before quiting
    app.aboutToQuit.connect(cleanup)

    window = MainApp()
    window.showMaximized()

    sys.exit(app.exec())
