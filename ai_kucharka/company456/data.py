import logging
import os
from typing import Any

from ..core.data import Data, ExcelFile, Info, WordFile
from ..utils import clean_value
from .config import ORDER_LABELS, PROTOCOL_LABELS, RESULT_COLUMNS


class Company456Data(Data):
    excel_file_cls = ExcelFile
    word_file_cls = WordFile

    def __init__(self, root: str, order_name: str, logger: logging.Logger) -> None:
        super().__init__(root, order_name, logger)
        self.info: dict[str, Any] = {
            "order": {key: [] for key in ORDER_LABELS},
            "protocols": [],
        }

    def use_file(self, file: ExcelFile | WordFile) -> bool:
        return "faktura" not in os.path.basename(file.name).lower()

    def extract_file_information(self, file: ExcelFile | WordFile) -> None:
        if isinstance(file, WordFile):
            for key, value in file.find_labelled_paragraphs(ORDER_LABELS):
                self.info["order"][key].append(Info(value=clean_value(value), source=file.name))

        header = file.find_labelled_block(PROTOCOL_LABELS)
        if len(header) == 0:
            return
        results = file.find_labelled_table(RESULT_COLUMNS)
        self.info["protocols"].append({"source": file.name, **header, "results": results})

    def postprocess_information(self) -> None:
        # Only the latest revision of each protocol is kept
        latest = {}
        for protocol in self.info["protocols"]:
            number = protocol.get("protocol_number")
            if number not in latest or protocol.get("revision", 0) > latest[number].get("revision", 0):
                latest[number] = protocol
        for protocol in self.info["protocols"]:
            if protocol not in latest.values():
                self.logger.info("Old revision skipped", extra={"file": protocol["source"], "type": "old_revision"})
        self.info["protocols"] = list(latest.values())
