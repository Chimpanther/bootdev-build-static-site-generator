from pathlib import Path
import sys

from block_markdown import markdown_to_html_node
from copy_static import copy_files_recursive


def extract_title(markdown: str) -> str:
    for line in markdown.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            if title:
                return title
    raise ValueError("Markdown document is missing an h1 title")


def generate_page(
    from_path: str,
    template_path: str,
    dest_path: str,
    basepath: str = "/",
) -> None:
    print(f"Generating page from {from_path} to {dest_path} using {template_path}")
    markdown = Path(from_path).read_text(encoding="utf-8")
    template = Path(template_path).read_text(encoding="utf-8")

    html_content = markdown_to_html_node(markdown).to_html()
    title = extract_title(markdown)
    full_html = (
        template.replace("{{ Title }}", title)
        .replace("{{ Content }}", html_content)
        .replace('href="/', f'href="{basepath}')
        .replace('src="/', f'src="{basepath}')
    )

    destination = Path(dest_path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(full_html, encoding="utf-8")


def generate_pages_recursive(
    dir_path_content: str | Path,
    template_path: str | Path,
    dest_dir_path: str | Path,
    basepath: str = "/",
) -> None:
    source_dir = Path(dir_path_content)
    template = Path(template_path)
    destination_dir = Path(dest_dir_path)

    if not source_dir.is_dir():
        raise FileNotFoundError(f"Content directory does not exist: {source_dir}")

    for source_path in sorted(source_dir.iterdir()):
        if source_path.is_dir():
            generate_pages_recursive(
                source_path,
                template,
                destination_dir / source_path.name,
                basepath,
            )
        elif source_path.suffix == ".md":
            destination_path = destination_dir / f"{source_path.stem}.html"
            generate_page(
                str(source_path), str(template), str(destination_path), basepath
            )


def main() -> None:
    project_root = Path(__file__).resolve().parent.parent
    basepath = sys.argv[1] if len(sys.argv) > 1 else "/"
    static_dir = project_root / "static"
    content_dir = project_root / "content"
    template_path = project_root / "template.html"
    docs_dir = project_root / "docs"

    copy_files_recursive(static_dir, docs_dir)
    generate_pages_recursive(content_dir, template_path, docs_dir, basepath)


if __name__ == "__main__":
    main()
