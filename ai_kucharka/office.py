import hashlib
import logging
import os
import platform
import shutil
import subprocess
from typing import Any

import psutil

if platform.system() == "Windows":
    import win32com.client as win32


class MSOffice:
    """Converts old .doc and .xls files with MS Office on Windows.

    Word and Excel are started only when the first file of the given type is converted.
    """

    def __init__(self, logger: logging.Logger) -> None:
        self.logger = logger
        self._word = None
        self._excel = None

    @property
    def word(self) -> Any:
        if self._word is None:
            self.kill_all(("WINWORD.EXE",))
            self._word = win32.Dispatch("Word.Application")
            self._word.Visible = False
            self._word.DisplayAlerts = False
        return self._word

    @property
    def excel(self) -> Any:
        if self._excel is None:
            self.kill_all(("EXCEL.EXE",))
            os.environ["EXCEL_DISABLE_APPADDINS"] = "1"
            self._excel = win32.Dispatch("Excel.Application")
            self._excel.Visible = False
            self._excel.DisplayAlerts = False

            # Disconnect Excel macros
            self._excel.AutomationSecurity = 3
            try:
                for addin in self._excel.COMAddIns:
                    addin.Connect = False
            except Exception:
                pass
        return self._excel

    def close(self) -> None:
        if self._word is not None:
            self._word.Quit()
            self._word = None
        if self._excel is not None:
            self._excel.Quit()
            self._excel = None

    def convert_file(self, input_path: str, output_path: str) -> None:
        input_path = os.path.abspath(input_path)
        output_path = os.path.abspath(output_path)

        _, ext = os.path.splitext(input_path.lower())
        if ext not in [".doc", ".xls"]:
            raise ValueError("Unsupported extension. Should be doc or xls only.")

        doc = None
        try:
            if ext == ".doc":
                doc = self.word.Documents.Open(input_path, ReadOnly=True)
                doc.SaveAs(output_path, FileFormat=16)
            elif ext == ".xls":
                doc = self.excel.Workbooks.Open(input_path, ReadOnly=True, CorruptLoad=1)
                doc.SaveAs(output_path, FileFormat=51)
        except Exception as e:
            self.logger.warning("Conversion failed", extra={"file": input_path, "type": "failed_conversion", "error": str(e)})
        finally:
            if doc is not None:
                try:
                    doc.Close()
                except Exception:
                    pass

    @classmethod
    def kill_all(cls, names: tuple[str, ...] = ("EXCEL.EXE", "WINWORD.EXE")) -> None:
        for proc in psutil.process_iter(["name"]):
            if proc.info["name"] in names:
                try:
                    proc.kill()
                except psutil.NoSuchProcess:
                    pass


def convert_office_file(
    input_path: str,
    output_dir: str | None = None,
    output_file_name: str | None = None,
    office: MSOffice | None = None,
) -> str:
    """Converts an old .doc or .xls file to .docx or .xlsx.

    LibreOffice is used on Linux and Mac, MS Office on Windows. The conversion is skipped
    if the converted file exists and is newer than the original.

    Args:
        input_path (str): Path to the .doc or .xls file.
        output_dir (str | None, optional): Folder for the converted file, the folder of the original if None.
        output_file_name (str | None, optional): Name of the converted file, a hash of the input path if None.
        office (MSOffice | None, optional): MS Office instance, required on Windows.

    Returns:
        Path to the converted file.
    """

    basename = os.path.basename(input_path)
    name, ext = os.path.splitext(basename)
    ext = ext.lower()

    if ext not in [".doc", ".xls"]:
        raise ValueError("Only .doc and .xls files can be converted")

    # Output folder
    if output_dir is None:
        output_dir = os.path.dirname(input_path)
    output_dir = os.path.abspath(output_dir)
    os.makedirs(output_dir, exist_ok=True)

    # Output filename
    if output_file_name is None:
        hash_id = hashlib.sha256(input_path.encode()).hexdigest()[:16]
        output_file_name = f"{hash_id}{ext}x"
    output_path = os.path.join(output_dir, output_file_name)

    # Skip if already exists and was not modified later
    if os.path.exists(output_path) and os.path.getmtime(output_path) > os.path.getmtime(input_path):
        return output_path

    # Convert the file
    system = platform.system()
    if system in ["Linux", "Darwin"]:
        subprocess.call(["soffice", "--headless", "--convert-to", ext[1:] + "x", "--outdir", output_dir, input_path])
        expected_output = os.path.join(output_dir, f"{name}{ext}x")
        if os.path.exists(expected_output):
            shutil.move(expected_output, output_path)
        else:
            raise FileNotFoundError(f"LibreOffice did not produce: {expected_output}")
    elif system == "Windows":
        if office is None:
            raise ValueError("office instance required on Windows")
        office.convert_file(input_path, output_path)
    else:
        raise OSError("Unsupported OS")

    return output_path
