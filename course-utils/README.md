# Course utilities

Optional Python helpers shared by the course material. Keep functions here
when they are reused across lessons or when moving implementation details out
of a page makes the teaching narrative easier to follow.

The root Pixi environment installs this package in editable mode, so source
changes are available on the next render without a separate installation
step. Rename or remove the package by following the root README checklist.

For a wheel release, bump the package version in `pyproject.toml`, refresh
`pixi.lock`, and run `pixi run --locked build-wheel`. Add the new wheel from
`dist/` to `course-notes/wheels/` and update the notebook installation URLs
to that filename. Keep previous wheels at their original paths. Run
`pixi run --locked check-wheel` to validate the build before publishing.
