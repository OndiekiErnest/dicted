"""Custom data models."""

from __future__ import annotations

from typing import Any, Iterable

import orjson
from PyQt6.QtCore import Qt, QModelIndex, QAbstractItemModel, QMimeData, QVariant
from PyQt6.QtGui import QFont

from constants import MODEL_FILE, NestedDict, SupportedValue
from utils import read_json, save_json


class DictTreeItem:
    """Tree node class"""

    __slots__ = ("key", "value", "parent", "children")

    def __init__(
        self,
        key: str,
        value: SupportedValue = None,
        parent=None,
    ):
        self.key = key
        self.value = value
        self.parent: "DictTreeItem" | None = parent
        self.children: list[DictTreeItem] = []

    def __len__(self):
        """len(`value`) if `value` is a list else len of children"""
        if isinstance(self.value, list):
            return len(self.value)

        return self.child_count()

    def __bool__(self):
        """
        return True if this has key or children

        For example, `root` has no key but has children
        """
        return bool(self.key) or bool(self.children)

    def value_str(self):
        """return str representation of a value, if value is either a list or dict"""
        if isinstance(self.value, (dict, list)):
            vlen = len(self)
            return f"({vlen} item)" if vlen == 1 else f"({vlen} items)"

    def child(self, row: int) -> "DictTreeItem" | None:
        if 0 <= row < self.child_count():
            return self.children[row]

    def child_count(self) -> int:
        return len(self.children)

    def row(self) -> int:
        if self.parent:
            return self.parent.children.index(self)
        return 0

    def add_child(self, child: "DictTreeItem"):
        """append  `child` to `children`"""
        child.parent = self
        self.children.append(child)

    def insert_child(self, row: int, child: "DictTreeItem"):
        """insert a child at specified `row` in `children`"""
        child.parent = self
        self.children.insert(row, child)

    def remove_child(self, row: int) -> bool:
        """remove a child at `row` from `children`"""
        if 0 <= row < len(self.children):
            self.children.pop(row)
            return True
        return False

    def to_dict(self) -> dict:
        """convert this item to dict"""
        return {
            "key": self.key,
            "value": self.value,
            "children": [child.to_dict() for child in self.children],
        }

    @classmethod
    def from_dict(cls, data: dict, parent: "DictTreeItem" = None) -> "DictTreeItem":
        """create an instance of this item from dict data, for a specified parent"""
        item = cls(data["key"], data.get("value"), parent)
        for child_data in data.get("children", []):
            child = cls.from_dict(child_data, item)
            item.add_child(child)
        return item


class DictTreeModel(QAbstractItemModel):
    """Custom item model"""

    MIME_TYPE = "application/x-dicttreeitem"

    def __init__(
        self,
        *args,
        data: NestedDict = None,
        headers: Iterable[str] = None,
        **kwargs,
    ):
        super().__init__(*args, **kwargs)

        self.header_names = headers or ["Key", "Value"]

        self.root = DictTreeItem("")
        self.from_dict(data or {}, self.root)

    def from_dict(self, data: NestedDict, parent: DictTreeItem):
        """Recursively load data"""

        for key, value in data.items():
            item = DictTreeItem(key, value=value, parent=parent)
            parent.add_child(item)

            if isinstance(value, dict):
                self.from_dict(value, item)

    def index(
        self,
        row: int,
        column: int,
        parent: QModelIndex = QModelIndex(),
    ) -> QModelIndex:
        """get item index"""
        if not parent.isValid():
            parent_item = self.root
        else:
            parent_item: DictTreeItem = parent.internalPointer()

        if child_item := parent_item.child(row):
            return self.createIndex(row, column, child_item)

        return QModelIndex()

    def parent(self, index: QModelIndex = QModelIndex()) -> QModelIndex:
        """get parent's index"""
        if not index.isValid():
            return QModelIndex()

        child_item: DictTreeItem = index.internalPointer()
        parent_item = child_item.parent

        if parent_item is self.root:
            return QModelIndex()

        return self.createIndex(parent_item.row(), 0, parent_item)

    def rowCount(self, parent: QModelIndex = QModelIndex()) -> int:
        if not parent.isValid():
            parent_item = self.root
        else:
            parent_item: DictTreeItem = parent.internalPointer()

        return parent_item.child_count()

    def columnCount(self, parent: QModelIndex = QModelIndex()) -> int:
        return 2  # Key, Value

    def headerData(
        self, section: int, orientation: Qt.Orientation, role: Qt.ItemDataRole
    ):
        if orientation == Qt.Orientation.Horizontal:
            header = self.header_names[section]

            if role == Qt.ItemDataRole.DisplayRole:
                return header
            elif role == Qt.ItemDataRole.EditRole:
                return header

    def data(self, index: QModelIndex, role=Qt.ItemDataRole.DisplayRole) -> Any:
        if not index.isValid():
            return QVariant()

        col = index.column()

        if role == Qt.ItemDataRole.DisplayRole:
            item: DictTreeItem = index.internalPointer()

            if col == 0:
                return item.key

            elif col == 1:
                return item.value_str() or item.value

        elif role == Qt.ItemDataRole.EditRole:
            item: DictTreeItem = index.internalPointer()
            if col == 0:
                return item.key

            elif col == 1:
                return item.value

        elif role == Qt.ItemDataRole.FontRole:

            if col == 0:
                font = QFont()
                font.setBold(True)
                return font

            if col == 1:
                item: DictTreeItem = index.internalPointer()
                if isinstance(item.value, (dict, list)):
                    font = QFont()
                    font.setBold(True)
                    return font

        return QVariant()

    def setData(
        self,
        index: QModelIndex,
        value: SupportedValue,
        role: int = Qt.ItemDataRole.EditRole,
    ) -> bool:
        if role != Qt.ItemDataRole.EditRole or not index.isValid():
            return False

        item = index.internalPointer()
        col = index.column()

        if col == 0:
            if not value or not isinstance(value, str):
                return False

            # if key changed to another already existent key in the parent
            if item.key != value and self.key_exists(value, item.parent, exclude=item):
                return False

            item.key = value

        elif col == 1:
            if isinstance(item.value, dict):
                return False

            item.value = value

        else:
            return False

        self.dataChanged.emit(index, index)
        return True

    def setHeaderData(
        self,
        section: int,
        orientation: Qt.Orientation,
        value: str,
        role=Qt.ItemDataRole.EditRole,
    ):
        if role != Qt.ItemDataRole.EditRole:
            return False

        if orientation == Qt.Orientation.Horizontal:
            self.header_names[section] = value
            self.headerDataChanged.emit(orientation, section, section)
            return True

    def flags(self, index: QModelIndex) -> Qt.ItemFlag:
        if not index.isValid():
            return super().flags(index) | Qt.ItemFlag.ItemIsDropEnabled

        flags = (
            Qt.ItemFlag.ItemIsEnabled
            | Qt.ItemFlag.ItemIsSelectable
            | Qt.ItemFlag.ItemIsEditable
            | Qt.ItemFlag.ItemIsDragEnabled
            | Qt.ItemFlag.ItemIsDropEnabled
        )

        return flags

    # drag-n-drop implementation
    def supportedDropActions(self):
        return Qt.DropAction.MoveAction

    def mimeTypes(self):
        return [self.MIME_TYPE]

    def mimeData(self, indexes: list[QModelIndex]):
        # support dragging multiple items
        if not indexes:
            return

        item = indexes[-1].internalPointer()
        row_data = {
            "data": item.to_dict(),
            "path": self._get_path(item),
        }

        encoded = orjson.dumps(row_data)

        mime_data = QMimeData()
        mime_data.setData(self.MIME_TYPE, encoded)
        return mime_data

    def dropMimeData(
        self,
        data: QMimeData,
        action: Qt.DropAction,
        row: int,
        column: int,
        parent: QModelIndex,
    ):
        if action != Qt.DropAction.MoveAction:
            return False
        if not data.hasFormat(self.MIME_TYPE):
            return False

        encoded = bytes(data.data(self.MIME_TYPE))
        row_data: dict = orjson.loads(encoded)

        subtree_dict = row_data["data"]
        path = row_data["path"]

        dragged_item = self._item_from_path(path)
        if dragged_item is None:
            return False

        new_parent = parent.internalPointer() if parent.isValid() else self.root
        # skip if new_parent is neither a dict or root
        if not isinstance(new_parent.value, dict) and new_parent is not self.root:
            return False

        # prevent dropping parent into a child/descendant, avoids cycles
        if self._is_descendant(dragged_item, new_parent):
            return False

        dragged_parent = dragged_item.parent
        dragged_row = dragged_item.row()
        dragged_parent_index = self._index_from_item(dragged_parent)

        insert_row = row if row != -1 else new_parent.child_count()
        new_row = insert_row

        # check if same parent
        if dragged_parent is new_parent:
            if dragged_row < insert_row:
                # adjust so we insert between
                new_row -= 1

            if dragged_row == insert_row:
                return False

        # deserialize to create a new item
        new_item = DictTreeItem.from_dict(subtree_dict)

        # remove the source item
        self.beginRemoveRows(dragged_parent_index, dragged_row, dragged_row)
        dragged_parent.remove_child(dragged_row)
        self.endRemoveRows()

        # insert the new item at the adjusted position
        self.beginInsertRows(parent, new_row, new_row)
        new_parent.insert_child(new_row, new_item)
        self.endInsertRows()

        return True

    def _get_path(self, item: DictTreeItem) -> list[int]:
        """traverse the tree bottom up from item"""
        path = []
        current = item
        while current is not self.root:
            path.append(current.row())
            current = current.parent
        # reverse so next time we traverse top down
        path.reverse()
        return path

    def _item_from_path(self, path: list[int]) -> DictTreeItem | None:
        """traverse the tree and locate item at path"""
        item = self.root
        for r in path:
            item = item.child(r)
            if item is None:
                return

        return item

    def _index_from_item(self, item: DictTreeItem) -> QModelIndex:
        """create model index for item"""
        if item is self.root:
            return QModelIndex()
        return self.createIndex(item.row(), 0, item)

    def _is_descendant(self, dragged: DictTreeItem, new_parent: DictTreeItem) -> bool:
        """check if dragged item is also the new parent"""

        current = new_parent
        while current is not None:
            if current is dragged:
                return True

            current = current.parent

        return False

    def key_exists(
        self,
        key: str,
        parent: DictTreeItem,
        exclude: DictTreeItem = None,
    ) -> bool:
        for child in parent.children:
            if child != exclude and child.key == key:
                return True

        return False

    def add_child(self, key: str, value: SupportedValue, parent: QModelIndex):
        """Add new item to the model"""

        # TODO Investigate:
        # adding an item to a dict at the end of any level prints a warning:
        # QAbstractItemModel::endInsertRows:  Invalid index ( <int> , <int> ) in model
        parent_item = parent.internalPointer() if parent.isValid() else self.root

        if self.key_exists(key, parent_item):
            return False

        new_item = DictTreeItem(key, value, parent_item)

        row = parent_item.child_count()

        self.beginInsertRows(self.parent(parent), row, row)
        parent_item.add_child(new_item)
        self.endInsertRows()
        return True

    def insert_child(self, key: str, value: SupportedValue, index: QModelIndex):
        """Insert new item at index"""

        current_item = index.internalPointer() if index.isValid() else self.root
        parent_item = current_item.parent if current_item.parent else self.root

        if self.key_exists(key, parent_item):
            return False

        new_item = DictTreeItem(key, value, parent_item)

        row = current_item.row()
        self.beginInsertRows(self.parent(index), row, row)
        parent_item.children.insert(row, new_item)
        self.endInsertRows()
        return True

    def remove_item(self, index: QModelIndex):
        """Remove item from model"""
        if not index.isValid():
            return

        item = index.internalPointer()
        parent = item.parent
        row = item.row()

        self.beginRemoveRows(self.parent(index), row, row)
        parent.remove_child(row)
        self.endRemoveRows()

    def tree_data(self, from_item: DictTreeItem):
        """recursively build the data into a dict"""
        data = {}
        for item in from_item.children:

            if isinstance(item.value, dict):
                data[item.key] = self.tree_data(item)
            else:
                data[item.key] = item.value

        return data

    def to_dict(self):
        """get the headers and the underlying data as a dict"""
        data = self.tree_data(self.root)
        return {"headers": self.header_names, "treedata": data}

    def to_json(self, json_file: str = MODEL_FILE):
        """save the model data to a json file"""
        try:
            save_json(json_file, self.to_dict())
        except Exception:
            # ignore the error
            pass

    @classmethod
    def from_json(cls, json_file: str = MODEL_FILE):
        """read and populate data from json file"""
        try:
            read_data = read_json(json_file)
        except Exception:
            read_data = []

        if read_data:
            headers = read_data.pop("headers", None)
            tree_data = read_data.pop("treedata", None)

            return cls(data=tree_data, headers=headers)

        return cls()  # empty data and default headers


# create model instance from backup file
tree_model = DictTreeModel.from_json()
