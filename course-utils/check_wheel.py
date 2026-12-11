"""Verify that the checked-in release matches the wheel built from source."""

import argparse
import tomllib
from email import message_from_bytes
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen
from zipfile import ZipFile

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name


ROOT = Path(__file__).resolve().parent.parent
WHEEL_DIR = ROOT / "course-notes/wheels"
PAGES_WHEELS = "https://au-mbg.github.io/playground_ss/wheels/"


def check_published_wheels():
    for wheel in sorted(WHEEL_DIR.glob("*.whl")):
        try:
            with urlopen(PAGES_WHEELS + wheel.name, timeout=30) as response:
                published = response.read()
        except HTTPError as error:
            if error.code == 404:
                continue
            raise
        if published != wheel.read_bytes():
            raise SystemExit(f"{wheel.name} already exists on Pages with different contents")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--published", action="store_true", help="check existing Pages wheels")
    args = parser.parse_args()
    project = tomllib.loads((ROOT / "course-utils/pyproject.toml").read_text(
        encoding="utf-8"
    ))["project"]
    version = project["version"]
    filename = f"course_utils-{version}-py3-none-any.whl"
    release = WHEEL_DIR / filename
    expected = {Requirement(spec) for spec in project["dependencies"]}
    expected.update(
        Requirement(f'{spec}; extra == "{extra}"')
        for extra, specs in project["optional-dependencies"].items()
        for spec in specs
    )

    with ZipFile(ROOT / "dist" / filename) as built, ZipFile(release) as published:
        metadata = message_from_bytes(
            built.read(f"course_utils-{version}.dist-info/METADATA")
        )
        actual = {Requirement(spec) for spec in metadata.get_all("Requires-Dist", [])}
        if (
            canonicalize_name(metadata["Name"]) != "course-utils"
            or metadata["Version"] != version
            or metadata["Requires-Python"] != project["requires-python"]
            or set(metadata.get_all("Provides-Extra", [])) != set(project["optional-dependencies"])
            or actual != expected
        ):
            raise SystemExit(f"{filename} metadata does not match pyproject.toml")

        # Compare members so ZIP timestamps and compression do not affect the check.
        members = {member for member in built.namelist() if not member.endswith("/")}
        release_members = {
            member for member in published.namelist() if not member.endswith("/")
        }
        if members != release_members or any(
            built.read(member) != published.read(member) for member in sorted(members)
        ):
            raise SystemExit(
                f"{release.relative_to(ROOT)} differs from the current build. "
                "Bump the package version and add a new wheel release."
            )

    print(f"Verified metadata and release contents for {filename}")
    if args.published:
        check_published_wheels()
        print("Existing Pages wheel URLs retain their original bytes")


if __name__ == "__main__":
    main()
