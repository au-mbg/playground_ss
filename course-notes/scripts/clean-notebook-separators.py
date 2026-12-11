"""Clean separator cells and make exported notebook images portable."""

import hashlib
import html
import json
import os
import re
from pathlib import Path
from urllib.parse import quote, unquote


def is_separator_cell(cell):
    return (
        cell["cell_type"] in ("markdown", "raw")
        and "".join(cell["source"]).strip() == "<!-- #cell -->"
    )


def make_images_portable(cell):
    attachments = cell.get("attachments")
    if cell["cell_type"] != "markdown" or not attachments:
        return False

    source = "".join(cell["source"])
    changed = False
    for name, bundle in list(attachments.items()):
        svg = bundle.get("image/svg+xml")
        if svg:
            # JupyterLab's attachment resolver excludes SVG. An img data URL
            # retains the original vector bytes while rendering as an image.
            target = "data:image/svg+xml;base64," + "".join("".join(svg).split())
        elif not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", name):
            # Use an ASCII key that survives the browser's URL normalization.
            digest = hashlib.sha256(name.encode("utf-8")).hexdigest()
            extension = Path(unquote(name)).suffix
            if not re.fullmatch(r"\.[a-zA-Z0-9]+", extension):
                extension = ""
            portable = f"image-{digest}{extension}"
            target = f"attachment:{portable}"
        else:
            continue

        decoded = unquote(name)
        names = {name, decoded, quote(decoded, safe="/")}
        names.update(html.escape(alias) for alias in tuple(names))
        alternatives = "|".join(re.escape(alias) for alias in sorted(names, key=len, reverse=True))
        updated, count = re.subn(
            rf"""(\bsrc\s*=\s*["']|\]\(<?)attachment:(?:{alternatives})(?=["'\s)>])""",
            lambda match: match[1] + target,
            source,
        )
        if count:
            source = updated
            changed = True
            del attachments[name]
            if not svg:
                attachments[portable] = bundle

    if changed:
        cell["source"] = source.splitlines(keepends=True)
        if not attachments:
            del cell["attachments"]
    return changed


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
        images_changed = [make_images_portable(cell) for cell in cells]
        if len(cells) != len(notebook["cells"]) or any(images_changed):
            notebook["cells"] = cells
            path.write_text(
                json.dumps(notebook, ensure_ascii=False, indent=1) + "\n",
                encoding="utf-8",
            )


if __name__ == "__main__":
    main()
