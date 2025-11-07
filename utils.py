"""Utility functions."""

from constants import DEFAULT_VALUES
import orjson


def default_value(for_type: str):
    """Get the default value for the supported type"""
    return DEFAULT_VALUES.get(for_type, "")


def clear_layout(layout):
    """
    delete Qt widgets in a layout and inner layouts recursively
    """
    if layout is not None:
        while layout.count():
            child = layout.takeAt(0)
            if (widget := child.widget()) is not None:
                widget.deleteLater()
            else:
                clear_layout(child.layout())


def layout_first_widget(layout):
    """
    get the first occurance of Qt widget from a layout or inner layouts recursively
    """
    if layout is not None:
        while layout.count():
            child = layout.itemAt(0)
            if (widget := child.widget()) is not None:
                return widget
            else:
                clear_layout(child.layout())


def read_json(json_file: str):
    """read and return contents of json file, doesn't handle exceptions"""
    with open(json_file, "rb") as file:
        return orjson.loads(file.read())


def save_json(json_file: str, data: dict):
    """save data to json file, doesn't handle exceptions"""
    with open(json_file, "wb") as file:
        serialized = orjson.dumps(data, option=orjson.OPT_INDENT_2)
        file.write(serialized)
