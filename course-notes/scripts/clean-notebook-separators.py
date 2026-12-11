"""Remove standalone separator cells after Quarto has split the notebook."""

import json
import os
from pathlib import Path


def is_separator_cell(cell):
    return (
        cell["cell_type"] in ("markdown", "raw")
        and "".join(cell["source"]).strip() == "<!-- #cell -->"
    )


def main():
    output_list = os.environ.get("QUARTO_USE_FILE_FOR_PROJECT_OUTPUT_FILES")
    outputs = (
        Path(output_list).read_text(encoding="utf-8")
        if output_list
        else os.environ.get("QUARTO_PROJECT_OUTPUT_FILES", "")
    )
    for output in outputs.splitlines():
        path = Path(output)
        if path.suffix != ".ipynb":
            continue

        notebook = json.loads(path.read_text(encoding="utf-8"))
        cells = [cell for cell in notebook["cells"] if not is_separator_cell(cell)]
        if len(cells) != len(notebook["cells"]):
            notebook["cells"] = cells
            path.write_text(
                json.dumps(notebook, ensure_ascii=False, indent=1) + "\n",
                encoding="utf-8",
            )


if __name__ == "__main__":
    main()
