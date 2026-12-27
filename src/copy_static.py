from __future__ import annotations

import shutil
from pathlib import Path


def copy_files_recursive(source: str | Path, destination: str | Path) -> None:
    source_path = Path(source)
    destination_path = Path(destination)

    if not source_path.is_dir():
        raise FileNotFoundError(f"Source directory does not exist: {source_path}")

    if destination_path.exists():
        shutil.rmtree(destination_path)
    destination_path.mkdir(parents=True)

    _copy_directory_contents(source_path, destination_path)


def _copy_directory_contents(source: Path, destination: Path) -> None:
    for source_item in sorted(source.iterdir()):
        destination_item = destination / source_item.name
        if source_item.is_dir():
            destination_item.mkdir()
            _copy_directory_contents(source_item, destination_item)
        else:
            shutil.copy2(source_item, destination_item)
            print(f"Copied {source_item} -> {destination_item}")
