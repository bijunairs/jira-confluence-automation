import csv
import json
from pathlib import Path
from typing import Optional, Union


def csv_to_json(
    csv_path: Union[str, Path],
    json_path: Optional[Union[str, Path]] = None,
    indent: int = 2,
    encoding: str = "utf-8-sig",
) -> str:
    """Read a CSV file and convert it to a JSON array of objects.

    Each row becomes an object keyed by the CSV header names.

    Args:
        csv_path: Path to the input CSV file (first row must be the header).
        json_path: Optional path to write the JSON output to.
        indent: Indentation level for the JSON output.
        encoding: File encoding ("utf-8-sig" also handles Excel's BOM).

    Returns:
        The JSON string.

    Raises:
        FileNotFoundError: If the CSV file does not exist.
        ValueError: If the CSV file has no header row.
    """
    with open(csv_path, newline="", encoding=encoding) as f:
        reader = csv.DictReader(f)
        if reader.fieldnames is None:
            raise ValueError(f"CSV file has no header row: {csv_path}")
        rows = list(reader)

    json_text = json.dumps(rows, indent=indent, ensure_ascii=False)

    if json_path is not None:
        Path(json_path).write_text(json_text, encoding="utf-8")

    return json_text


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        sys.exit("Usage: python csv_to_json.py <input.csv> [output.json]")
    result = csv_to_json(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    if len(sys.argv) <= 2:
        print(result)