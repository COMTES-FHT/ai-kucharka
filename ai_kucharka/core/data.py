from __future__ import annotations

import json
import logging
import os
from abc import ABC, abstractmethod
from collections.abc import Mapping, Sequence
from typing import Any, ClassVar, TypedDict, TypeVar, cast

import numpy as np
import pandas as pd
from docx import Document
from numpy.typing import ArrayLike

from ..utils import (
    clean_value,
    collapse_whitespace,
    find_excel_files,
    find_word_files,
    remove_whiteshape,
    to_lower,
)

_default_logger = logging.getLogger(__name__)
_default_logger.addHandler(logging.NullHandler())


TypeComposition = list[tuple[str, str]]
TypeTest = tuple[list[Any], str, str]

TData = TypeVar("TData", bound="Data")


class Info(TypedDict):
    """One extracted value together with the document it was found in.

    It is a plain dictionary, so it can be saved to JSON without any conversion.
    Create it as `Info(value=x, source=file.name)`.
    """

    value: Any
    source: str


def to_python_str(x: Any) -> Any:
    return str(x) if isinstance(x, str) else x


class Table:
    def __init__(self, table: ArrayLike) -> None:

        table = np.asarray(table, dtype=object)
        if table.ndim == 1:
            table = table.reshape(1, -1)

        self.table = remove_whiteshape(table)
        self.table_lower = to_lower(collapse_whitespace(self.table))

    def find_values_next_to_labels(self, keywords: Sequence[str], adjacent: bool = True) -> list[str]:
        """Finds values in cells to the right of cells containing a keyword.

        Args:
            keywords (Sequence[str]): Lowercase labels to look for.
            adjacent (bool, optional): If true, the value is the cell right of the label.
                If false, it is the first non-empty cell right of the label (empty Excel cells are NaN).

        Returns:
            List of found values, empty values are not returned.
        """

        idx = np.isin(self.table_lower, keywords)
        ii, jj = np.where(idx)
        info = []
        for i, j in zip(ii, jj):
            # TODO: add merged cells
            row = self.table[i, j + 1 :]
            if adjacent:
                row = row[:1]
            row = [x for x in row if not pd.isnull(x)]
            if len(row) > 0 and row[0] != "":
                info.append(to_python_str(row[0]))
        return info

    def find_rows(self, columns: Sequence[str | tuple[str, ...]], header_row: int, skip_rows: int = 0) -> pd.DataFrame | None:
        """Extracts selected columns from a table with a header in a known row.

        Args:
            columns (Sequence[str | tuple[str, ...]]): Column names; a tuple lists alternative names of one column.
            header_row (int): Index of the header row.
            skip_rows (int, optional): Number of rows below the header to skip (such as units).

        Returns:
            Rows with a non-empty first column, or None if some column was not found.
        """

        if header_row >= len(self.table):
            return None
        idx = self._find_columns(header_row, columns)
        if idx is None:
            return None
        rows = [[to_python_str(x) for x in row[idx]] for row in self.table[header_row + 1 + skip_rows :] if not pd.isnull(row[idx[0]]) and row[idx[0]] != ""]
        return pd.DataFrame(rows, columns=self.table[header_row, idx])

    def find_block(self, anchors: Sequence[str]) -> pd.DataFrame | None:
        """Finds a rectangular block of cells starting at an anchor cell.

        The block starts at the first cell containing an anchor and continues down until the first empty cell
        in the anchor column. Columns span from the anchor column to the last non-empty column of the block.

        Args:
            anchors (Sequence[str]): Lowercase labels which start the block.

        Returns:
            The block without any header, or None if no anchor was found.
        """

        ii, jj = np.where(np.isin(self.table_lower, anchors))
        if len(ii) == 0:
            return None
        i, j = ii[0], jj[0]
        end = i + 1
        while end < len(self.table) and not pd.isnull(self.table[end, j]) and self.table[end, j] != "":
            end += 1
        block = self.table[i:end, j:]
        non_empty = [k for k in range(block.shape[1]) if any(not pd.isnull(x) and x != "" for x in block[:, k])]
        block = block[:, : max(non_empty) + 1]
        return pd.DataFrame([[to_python_str(x) for x in row] for row in block])

    def _find_columns(self, row: int, columns: Sequence[str | tuple[str, ...]]) -> list[int] | None:
        header = list(self.table_lower[row])
        idx = []
        for column in columns:
            names = column if isinstance(column, tuple) else (column,)
            names = to_lower(collapse_whitespace(remove_whiteshape(list(names))))
            # Index of the first name found in the header
            found = [header.index(name) for name in names if name in header]
            if len(found) == 0:
                return None
            idx.append(found[0])
        return idx


class File(ABC):
    def __init__(self, file_name: str, logger: logging.Logger, display_name: str | None = None) -> None:

        if display_name is None:
            display_name = file_name
        self.logger = logger
        self._tables: list[Table] | None = None
        self._file_name = file_name
        self._display_name = display_name

    @property
    def name(self) -> str:
        return self._display_name

    @property
    def tables(self) -> list[Table]:
        """All tables of the file, loaded only once and only when needed."""

        if self._tables is None:
            self._tables = self._load_tables()
        return self._tables

    @abstractmethod
    def _load_tables(self) -> list[Table]:
        pass

    def find_values_next_to_labels(self, keywords: Sequence[str], adjacent: bool = True) -> list[str]:
        """Finds values in cells to the right of cells containing a label in all tables of the file.

        Labels are compared case-insensitively and with normalized whitespace.

        Args:
            keywords (Sequence[str]): Labels to look for.
            adjacent (bool, optional): If true, the value is the cell right of the label.
                If false, it is the first non-empty cell right of the label.

        Returns:
            List of found values from all tables.
        """

        keywords_lower = to_lower(collapse_whitespace(remove_whiteshape(keywords)))
        info = []
        for table in self.tables:
            info = info + table.find_values_next_to_labels(keywords_lower, adjacent=adjacent)
        return info

    def find_blocks(self, anchors: Sequence[str]) -> list[pd.DataFrame]:
        """Finds a block of cells starting at an anchor in each table of the file, see `Table.find_block`.

        Args:
            anchors (Sequence[str]): Labels which start the block.

        Returns:
            List of found blocks, at most one per table.
        """

        anchors_lower = to_lower(collapse_whitespace(remove_whiteshape(anchors)))
        blocks = [table.find_block(anchors_lower) for table in self.tables]
        return [block for block in blocks if block is not None]

    def find_labelled_block(self, labels: Mapping[str, Sequence[str]]) -> dict[str, Any]:
        """Reads a block of "label | value" rows.

        The block starts at a label of the first key and continues down until the first empty row.
        Each row is mapped to a key whose labels contain the row label.

        Args:
            labels (Mapping[str, Sequence[str]]): Keys with lists of alternative labels.

        Returns:
            Dictionary of values. Unknown labels are kept as they are, empty values are dropped.
        """

        labels_lower = {key: to_lower(collapse_whitespace(remove_whiteshape(values))) for key, values in labels.items()}
        blocks = self.find_blocks(next(iter(labels.values())))
        result = {}
        if len(blocks) == 0:
            return result
        for row in blocks[0].itertuples(index=False):
            label = clean_value(row[0])
            label_lower = to_lower(collapse_whitespace(remove_whiteshape([str(label)])))[0]
            key = next((key for key, values in labels_lower.items() if label_lower in values), str(label))
            values = [clean_value(x) for x in row[1:]]
            values = [x for x in values if x is not None]
            if len(values) > 0:
                result[key] = values[0]
        return result

    def find_labelled_table(self, columns: Mapping[str, Sequence[str]]) -> list[dict[str, Any]]:
        """Reads tables whose header row starts with a label of the first key.

        Each column is mapped to a key whose labels contain the column name. The table continues down
        until the first empty cell in the first column.

        Args:
            columns (Mapping[str, Sequence[str]]): Keys with lists of alternative column names.

        Returns:
            List of rows as dictionaries. Unknown columns are kept as they are, empty cells become None.
        """

        columns_lower = {key: to_lower(collapse_whitespace(remove_whiteshape(values))) for key, values in columns.items()}
        blocks = self.find_blocks(next(iter(columns.values())))
        rows = []
        for block in blocks:
            keys = []
            for label in block.iloc[0]:
                label = clean_value(label)
                label_lower = to_lower(collapse_whitespace(remove_whiteshape([str(label)])))[0]
                key = next((key for key, values in columns_lower.items() if label_lower in values), str(label))
                keys.append(key)
            for row in block.iloc[1:].itertuples(index=False):
                rows.append({key: clean_value(x) for key, x in zip(keys, row)})
        return rows

    def find_rows(self, *args, **kwargs) -> list[pd.DataFrame]:
        """Extracts selected columns from all tables of the file, see `Table.find_rows`.

        Returns:
            List of found tables, at most one per table of the file.
        """

        dfs = []
        for table in self.tables:
            df = table.find_rows(*args, **kwargs)
            if df is not None:
                dfs.append(df)
        return dfs


class WordFile(File):
    def __init__(self, file_name: str, logger: logging.Logger, **kwargs) -> None:
        super().__init__(file_name, logger, **kwargs)
        try:
            self.file = Document(self._file_name)
        except Exception:
            self.logger.warning("Unreadable file", extra={"file": self.name, "type": "unreadable_file"})
            self.file = None

    def get_paragraphs(self) -> list[str]:
        """Returns the text of all non-empty paragraphs outside tables."""

        if self.file is None:
            return []
        return [paragraph.text.strip() for paragraph in self.file.paragraphs if paragraph.text.strip()]

    def find_labelled_paragraphs(self, labels: dict[str, Sequence[str]], separator: str = ":") -> list[tuple[str, str]]:
        """Reads paragraphs of the form "label: value".

        Args:
            labels (dict[str, Sequence[str]]): Keys with lists of alternative labels.
            separator (str, optional): Separator between the label and the value.

        Returns:
            List of (key, value) pairs in document order. Paragraphs with unknown labels are skipped.
        """

        labels_lower = {key: to_lower(collapse_whitespace(remove_whiteshape(values))) for key, values in labels.items()}
        result = []
        for text in self.get_paragraphs():
            if separator not in text:
                continue
            label, value = text.split(separator, 1)
            label = to_lower(collapse_whitespace(remove_whiteshape([label])))[0]
            for key, values in labels_lower.items():
                if label in values:
                    result.append((key, value.strip()))
                    break
        return result

    def _load_tables(self) -> list[Table]:
        tables = []
        if self.file:
            try:
                for tab in self.file.tables:
                    table = []
                    for row in tab.rows:
                        # TODO: possibly skip the whole table
                        try:
                            row = [cell.text for cell in row.cells]
                        except ValueError:
                            continue
                        if any(r != "" for r in row):
                            table.append(row)
                    if len(table) > 0:
                        lens = [len(row) for row in table]
                        if len(np.unique(lens)) != 1:
                            max_len = max(lens)
                            table = [list(x) + [np.nan] * (max_len - len(x)) for x in table]
                        tables.append(Table(table))
            except Exception as e:
                self.logger.warning("Unreadable file", extra={"file": self.name, "type": "unreadable_file", "exception": str(e)})
                return []
        return tables

    def close(self) -> None:
        pass


class ExcelFile(File):
    def __init__(self, file_name: str, logger: logging.Logger, **kwargs) -> None:
        """Class for a single Excel file.

        It creates the Excel instance, extracts sheets.
        Does not load the content of the excel file yet.

        Args:
            file_name (str): Name of the Excel file.
        """

        super().__init__(file_name, logger, **kwargs)

        try:
            self.file = pd.ExcelFile(self._file_name)
            self.sheet_names = cast(list[str], self.file.sheet_names)
            assert all(isinstance(name, str) for name in self.sheet_names)
            if len(self.sheet_names) == 0:
                raise Exception("Excel file has no sheets")
        except Exception as e:
            self.logger.warning("Unreadable file", extra={"file": self.name, "type": "unreadable_file", "exception": str(e)})
            self.file = None
            self.sheet_names = []

    def _load_tables(self) -> list[Table]:
        if self.file and self.sheet_names:
            try:
                sheet = self.load_sheet(self.sheet_names[0])
                return [Table(sheet)]
            except Exception as e:
                self.logger.warning("Unreadable file", extra={"file": self.name, "type": "unreadable_file", "exception": str(e)})
        return []

    def load_sheet(self, sheet_name: str) -> pd.DataFrame:
        """Loads content of a single sheet from the file.

        Args:
            sheet_name (str): Name of the sheet.

        Returns:
            Loaded data.
        """

        return pd.read_excel(self.file, sheet_name, parse_dates=False)

    def load_sheets(self) -> dict[str, pd.DataFrame]:
        """Loads all sheets from the file and put them into a dictionary.

        Returns:
            Loaded data.
        """

        return {sheet_name: self.load_sheet(sheet_name) for sheet_name in self.sheet_names}

    def close(self) -> None:
        if self.file is not None:
            try:
                self.file.close()
            except Exception as e:
                self.logger.warning("File did not close", extra={"file": self.name, "type": "closing_error", "exception": str(e)})


class Data(ABC):
    """Base class for information extracted from one order.

    A company implementation sets `excel_file_cls` and `word_file_cls`, implements `extract_file_information`
    and optionally overrides `use_file` and `postprocess_information`. Results are stored in `self.info`.
    """

    excel_file_cls: ClassVar[type[ExcelFile]]
    word_file_cls: ClassVar[type[WordFile]]
    # If False, only results_to_json() is saved, without root, file names and metadata
    save_envelope: ClassVar[bool] = True

    def __init__(
        self,
        root: str,
        order_name: str,
        logger: logging.Logger,
    ) -> None:

        self.root = root
        self.order_name = order_name
        self.logger = logger
        self.files: list[ExcelFile | WordFile] = []
        self.file_names: list[str] = []
        self.metadata = pd.DataFrame()
        self.info: Any = None

    def __len__(self) -> int:
        return len(self.metadata)

    def extract_files(self, **kwargs) -> None:
        """Finds all Word and Excel files of the order and opens them.

        Old formats (.doc, .xls) are converted to new ones first.

        Args:
            **kwargs: Passed to `convert_office_file`, such as `output_dir` and `office`.
        """

        original_names, converted_names = find_excel_files(self.root, **kwargs)
        metadata1 = pd.DataFrame(
            {
                "original_name": original_names,
                "converted_name": converted_names,
                "base_name": [os.path.splitext(os.path.basename(file_name))[0] for file_name in original_names],
                "type": "excel",
            }
        )
        files1 = [self.excel_file_cls(x, self.logger, display_name=y) for x, y in zip(converted_names, original_names)]

        original_names, converted_names = find_word_files(self.root, **kwargs)
        metadata2 = pd.DataFrame(
            {
                "original_name": original_names,
                "converted_name": converted_names,
                "base_name": [os.path.splitext(os.path.basename(file_name))[0] for file_name in original_names],
                "type": "word",
            }
        )
        files2 = [self.word_file_cls(x, self.logger, display_name=y) for x, y in zip(converted_names, original_names)]

        self.files = files1 + files2
        self.file_names = [file.name for file in self.files]
        self.metadata = pd.concat((metadata1, metadata2)).reset_index(drop=True)

    def use_file(self, file: ExcelFile | WordFile) -> bool:
        """Decides whether information is extracted from a file. All files are used by default.

        Args:
            file (ExcelFile | WordFile): The file.

        Returns:
            True if the file should be used.
        """

        return True

    def extract_information(self) -> None:
        """Extracts information from all used files and postprocesses it."""

        for file in self.files:
            if self.use_file(file):
                self.extract_file_information(file)
        self.postprocess_information()

    @abstractmethod
    def extract_file_information(self, file: ExcelFile | WordFile) -> None:
        """Extracts company-specific information from one file and stores it in `self.info`.

        Args:
            file (ExcelFile | WordFile): The file.
        """

    def postprocess_information(self) -> None:
        """Processes information after all files were used, such as removing duplicates. Does nothing by default."""

        pass

    def results_to_json(self) -> Any:
        """Converts `self.info` to values which can be saved to JSON. Override if `self.info` contains other objects.

        Returns:
            JSON-friendly results.
        """

        return self.info

    def results_from_json(self, results: Any) -> None:
        """Restores `self.info` from saved results. Override together with `results_to_json`.

        Args:
            results (Any): Results loaded from JSON.
        """

        self.info = results

    def to_json(self) -> dict[str, Any]:
        return {
            "data_class": type(self).__name__,
            "root": self.root,
            "order_name": self.order_name,
            "file_names": self.file_names,
            "metadata": self.metadata.to_dict(orient="list"),
            "results": self.results_to_json(),
        }

    @classmethod
    def from_json(cls: type[TData], obj: dict[str, Any], logger: logging.Logger | None = None) -> TData:
        if obj["data_class"] != cls.__name__:
            raise TypeError(f"Loaded object is of type {obj['data_class']}, expected {cls.__name__}")
        if logger is None:
            logger = _default_logger
        data = cls(obj["root"], obj["order_name"], logger)
        data.file_names = obj["file_names"]
        data.metadata = pd.DataFrame(obj["metadata"])
        data.results_from_json(obj["results"])
        return data

    @classmethod
    def load(cls: type[TData], path: str, logger: logging.Logger | None = None) -> TData:
        """Loads results saved by `save`. Files are not opened again.

        Args:
            path (str): Path to the JSON file.
            logger (logging.Logger | None, optional): Logger, a silent one is used if None.

        Returns:
            The loaded object.
        """

        with open(path, encoding="utf-8") as f:
            obj = json.load(f)
        if cls.save_envelope:
            return cls.from_json(obj, logger)
        if logger is None:
            logger = _default_logger
        order_name = os.path.splitext(os.path.basename(path))[0]
        data = cls("", order_name, logger)
        data.results_from_json(obj)
        return data

    def save(self, path: str) -> None:
        """Saves results to a JSON file.

        With `save_envelope = True`, the order name, file names and metadata are saved as well.

        Args:
            path (str): Path to the JSON file.
        """

        if self.save_envelope:
            obj = self.to_json()
        else:
            obj = self.results_to_json()
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, ensure_ascii=False, indent=2, default=str)

    def close_files(self) -> None:
        for file in self.files:
            file.close()
