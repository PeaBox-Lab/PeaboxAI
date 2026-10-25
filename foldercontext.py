
#!/usr/bin/env python3

"""
FolderContext
=============

Exports an entire project/folder into a single Markdown (.md) file.

The generated Markdown contains:

1. Source folder information
2. Full folder/file tree
3. Every readable text/source file
4. Filename
5. Relative file path
6. Full file path
7. File size
8. Detected code syntax
9. Exact source/text content inside Markdown code blocks
10. Summary of exported/skipped files

Binary files such as images, videos, PDFs, ZIPs, DOCX, XLSX, etc.
are listed but their binary contents are not inserted into Markdown.

RUN INTERACTIVELY
-----------------

Simply run:

    python foldercontext.py

The program will ask:

    Enter folder path to analyse:

Paste your folder, for example:

    C:\\Users\\rajeshkumar06\\OneDrive - Nagarro\\Documents\\Development\\pbx ai\\710\\PeaBox_Streamlit_LLM_Workbench_v7_10_0

Then it asks:

    Enter output Markdown file path:

Press ENTER to automatically create:

    PeaBox_Streamlit_LLM_Workbench_v7_10_0_FULL_CONTEXT.md

You can also provide your own output path.

COMMAND LINE USAGE
------------------

    python foldercontext.py "C:\\path\\to\\project"

Or:

    python foldercontext.py "C:\\path\\to\\project" "C:\\path\\project_context.md"

HELP
----

    python foldercontext.py --help
"""

from pathlib import Path
import argparse
import os
import sys
from datetime import datetime


VERSION = "1.0.0"


EXCLUDE_DIRS = {
    ".git",
    ".hg",
    ".svn",
    ".idea",
    ".vscode",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".cache",
    "node_modules",
    "venv",
    ".venv",
    "env",
    ".env",
    "dist",
    "build",
    "coverage",
    "htmlcov",
}


BINARY_EXTENSIONS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".webp",
    ".bmp",
    ".ico",
    ".pdf",
    ".zip",
    ".rar",
    ".7z",
    ".tar",
    ".gz",
    ".exe",
    ".dll",
    ".so",
    ".pyc",
    ".pyd",
    ".mp3",
    ".wav",
    ".ogg",
    ".flac",
    ".mp4",
    ".avi",
    ".mov",
    ".mkv",
    ".webm",
    ".doc",
    ".docx",
    ".xls",
    ".xlsx",
    ".ppt",
    ".pptx",
    ".db",
    ".sqlite",
    ".sqlite3",
    ".ttf",
    ".woff",
    ".woff2",
}


LANGUAGE_MAP = {
    ".py": "python",
    ".pyw": "python",
    ".js": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".jsx": "jsx",
    ".ts": "typescript",
    ".tsx": "tsx",
    ".json": "json",
    ".jsonl": "json",
    ".html": "html",
    ".htm": "html",
    ".css": "css",
    ".scss": "scss",
    ".sass": "sass",
    ".less": "less",
    ".md": "markdown",
    ".mdx": "mdx",
    ".yaml": "yaml",
    ".yml": "yaml",
    ".toml": "toml",
    ".ini": "ini",
    ".cfg": "ini",
    ".conf": "text",
    ".xml": "xml",
    ".sql": "sql",
    ".sh": "bash",
    ".bash": "bash",
    ".zsh": "bash",
    ".bat": "batch",
    ".cmd": "batch",
    ".ps1": "powershell",
    ".java": "java",
    ".c": "c",
    ".h": "c",
    ".cpp": "cpp",
    ".hpp": "cpp",
    ".cc": "cpp",
    ".cs": "csharp",
    ".go": "go",
    ".rs": "rust",
    ".php": "php",
    ".rb": "ruby",
    ".r": "r",
    ".lua": "lua",
    ".swift": "swift",
    ".kt": "kotlin",
    ".dart": "dart",
    ".vue": "vue",
    ".svelte": "svelte",
    ".astro": "astro",
    ".txt": "text",
    ".csv": "csv",
    ".log": "text",
}


SPECIAL_FILES = {
    "dockerfile": "dockerfile",
    "makefile": "makefile",
    "cmakelists.txt": "cmake",
    "requirements.txt": "text",
    "pyproject.toml": "toml",
    "package.json": "json",
    "package-lock.json": "json",
    ".gitignore": "text",
    ".gitattributes": "text",
    ".dockerignore": "text",
    ".editorconfig": "ini",
    ".env": "text",
    ".env.example": "text",
}


def print_banner():
    print()
    print("=" * 72)
    print("FolderContext v" + VERSION)
    print("Folder / Project to Markdown Context Exporter")
    print("=" * 72)
    print()


def clean_path(value):
    """
    Cleans a path copied from Windows Explorer or Command Prompt.
    """

    if not value:
        return ""

    value = value.strip()

    if value.startswith('"') and value.endswith('"'):
        value = value[1:-1]

    return value.strip()


def get_language(path):
    name = path.name.lower()

    if name in SPECIAL_FILES:
        return SPECIAL_FILES[name]

    return LANGUAGE_MAP.get(path.suffix.lower(), "text")


def is_binary_file(path):
    if path.suffix.lower() in BINARY_EXTENSIONS:
        return True

    try:
        with path.open("rb") as file:
            sample = file.read(8192)

        if b"\x00" in sample:
            return True

        return False

    except Exception:
        return True


def read_text_file(path):
    """
    Attempts several common text encodings.

    newline="" is used so Python does not intentionally normalize
    line endings while reading.
    """

    encodings = [
        "utf-8",
        "utf-8-sig",
        "utf-16",
        "cp1252",
        "latin-1",
    ]

    for encoding in encodings:
        try:
            with path.open(
                "r",
                encoding=encoding,
                newline=""
            ) as file:
                return file.read(), encoding

        except UnicodeDecodeError:
            continue

        except Exception as error:
            return None, str(error)

    return None, "Unable to decode file."


def safe_markdown_fence(content):
    """
    Creates a Markdown code fence that will not conflict
    with backticks already present in the source file.
    """

    longest = 0
    current = 0

    for char in content:
        if char == "`":
            current += 1

            if current > longest:
                longest = current
        else:
            current = 0

    return "`" * max(3, longest + 1)


def collect_files(root, output_file, include_hidden=False):
    files = []
    skipped_dirs = []

    for current_root, directories, filenames in os.walk(root):

        current_path = Path(current_root)

        allowed_directories = []

        for directory in directories:

            directory_path = current_path / directory

            if directory in EXCLUDE_DIRS:
                skipped_dirs.append(directory_path)
                continue

            if not include_hidden and directory.startswith("."):
                skipped_dirs.append(directory_path)
                continue

            allowed_directories.append(directory)

        directories[:] = allowed_directories

        for filename in filenames:

            path = current_path / filename

            if not include_hidden and filename.startswith("."):
                continue

            try:
                if path.resolve() == output_file.resolve():
                    continue
            except Exception:
                pass

            files.append(path)

    files.sort(
        key=lambda item: str(item).lower()
    )

    return files, skipped_dirs


def generate_tree(root, output_file, include_hidden=False):
    lines = [root.name + "/"]

    def walk(directory, prefix=""):

        try:
            children = []

            for child in directory.iterdir():

                if child.is_dir():

                    if child.name in EXCLUDE_DIRS:
                        continue

                    if not include_hidden and child.name.startswith("."):
                        continue

                else:

                    if not include_hidden and child.name.startswith("."):
                        continue

                    try:
                        if child.resolve() == output_file.resolve():
                            continue
                    except Exception:
                        pass

                children.append(child)

            children.sort(
                key=lambda item: (
                    not item.is_dir(),
                    item.name.lower()
                )
            )

        except Exception:
            return

        for index, child in enumerate(children):

            is_last = index == len(children) - 1

            connector = "└── " if is_last else "├── "

            suffix = "/" if child.is_dir() else ""

            lines.append(
                prefix +
                connector +
                child.name +
                suffix
            )

            if child.is_dir():

                extension = (
                    "    "
                    if is_last
                    else "│   "
                )

                walk(
                    child,
                    prefix + extension
                )

    walk(root)

    return "\n".join(lines)


def format_size(size):
    units = [
        "bytes",
        "KB",
        "MB",
        "GB",
    ]

    current = float(size)

    for unit in units:

        if current < 1024 or unit == "GB":

            if unit == "bytes":
                return str(int(current)) + " bytes"

            return "{:.2f} {}".format(
                current,
                unit
            )

        current /= 1024

    return str(size) + " bytes"


def export_folder(
    root_folder,
    output_file,
    include_hidden=False,
    max_size_mb=10
):

    root = Path(root_folder).expanduser().resolve()

    output = Path(output_file).expanduser().resolve()

    if not root.exists():
        print()
        print("ERROR")
        print("Folder does not exist:")
        print(root)
        print()
        return False

    if not root.is_dir():
        print()
        print("ERROR")
        print("The supplied path is not a folder:")
        print(root)
        print()
        return False

    output.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    max_size = max_size_mb * 1024 * 1024

    files, skipped_dirs = collect_files(
        root,
        output,
        include_hidden
    )

    total_files = len(files)

    text_files = 0
    binary_files = 0
    oversized_files = 0
    failed_files = 0

    print()
    print("SOURCE FOLDER")
    print("-------------")
    print(root)

    print()
    print("OUTPUT FILE")
    print("-----------")
    print(output)

    print()
    print("Files found:", total_files)
    print()
    print("Exporting...")
    print()

    with output.open(
        "w",
        encoding="utf-8",
        newline="\n"
    ) as md:

        md.write(
            "# Complete Folder Context\n\n"
        )

        md.write(
            "Generated by FolderContext v" +
            VERSION +
            "\n\n"
        )

        md.write(
            "## Project Information\n\n"
        )

        md.write(
            "- **Folder Name:** `" +
            root.name +
            "`\n"
        )

        md.write(
            "- **Source Folder:** `" +
            str(root) +
            "`\n"
        )

        md.write(
            "- **Generated:** `" +
            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ) +
            "`\n"
        )

        md.write(
            "- **Total Files Found:** `" +
            str(total_files) +
            "`\n"
        )

        md.write("\n")

        # ==================================================
        # DIRECTORY STRUCTURE
        # ==================================================

        md.write(
            "# Folder Structure\n\n"
        )

        md.write(
            "```text\n"
        )

        md.write(
            generate_tree(
                root,
                output,
                include_hidden
            )
        )

        md.write(
            "\n```\n\n"
        )

        # ==================================================
        # CONTENT
        # ==================================================

        md.write(
            "# File Contents\n\n"
        )

        for number, path in enumerate(
            files,
            start=1
        ):

            relative = path.relative_to(root)

            relative_text = relative.as_posix()

            print(
                "[{}/{}] {}".format(
                    number,
                    total_files,
                    relative_text
                )
            )

            md.write(
                "---\n\n"
            )

            md.write(
                "## File {}: `{}`\n\n".format(
                    number,
                    relative_text
                )
            )

            md.write(
                "- **Filename:** `" +
                path.name +
                "`\n"
            )

            md.write(
                "- **Relative Path:** `" +
                relative_text +
                "`\n"
            )

            md.write(
                "- **Full Path:** `" +
                str(path) +
                "`\n"
            )

            try:
                size = path.stat().st_size

            except Exception as error:

                md.write(
                    "- **Status:** Could not read metadata: " +
                    str(error) +
                    "\n\n"
                )

                failed_files += 1

                continue

            md.write(
                "- **Size:** `" +
                format_size(size) +
                "`\n"
            )

            language = get_language(path)

            md.write(
                "- **Syntax:** `" +
                language +
                "`\n"
            )

            md.write("\n")

            # ----------------------------------------------
            # File too large
            # ----------------------------------------------

            if size > max_size:

                md.write(
                    "> File content skipped because it is larger "
                    "than the configured limit of {} MB.\n\n".format(
                        max_size_mb
                    )
                )

                oversized_files += 1

                continue

            # ----------------------------------------------
            # Binary
            # ----------------------------------------------

            if is_binary_file(path):

                md.write(
                    "> Binary file detected. "
                    "The file is included in the folder structure, "
                    "but its binary contents are not inserted into "
                    "the Markdown document.\n\n"
                )

                binary_files += 1

                continue

            # ----------------------------------------------
            # Read source code/text
            # ----------------------------------------------

            content, encoding = read_text_file(path)

            if content is None:

                md.write(
                    "> Unable to read this file: " +
                    str(encoding) +
                    "\n\n"
                )

                failed_files += 1

                continue

            md.write(
                "- **Encoding:** `" +
                encoding +
                "`\n\n"
            )

            md.write(
                "### Exact File Content\n\n"
            )

            fence = safe_markdown_fence(content)

            md.write(
                fence +
                language +
                "\n"
            )

            md.write(content)

            if content and not content.endswith(
                ("\n", "\r")
            ):
                md.write("\n")

            md.write(
                fence +
                "\n\n"
            )

            text_files += 1

        # ==================================================
        # SUMMARY
        # ==================================================

        md.write(
            "---\n\n"
        )

        md.write(
            "# Export Summary\n\n"
        )

        md.write(
            "- **Files discovered:** {}\n".format(
                total_files
            )
        )

        md.write(
            "- **Text/code files exported:** {}\n".format(
                text_files
            )
        )

        md.write(
            "- **Binary files listed:** {}\n".format(
                binary_files
            )
        )

        md.write(
            "- **Oversized files skipped:** {}\n".format(
                oversized_files
            )
        )

        md.write(
            "- **Files that failed:** {}\n".format(
                failed_files
            )
        )

        md.write(
            "- **Excluded directories:** {}\n".format(
                len(skipped_dirs)
            )
        )

    print()
    print("=" * 72)
    print("EXPORT COMPLETE")
    print("=" * 72)

    print()
    print("Markdown file created:")
    print()
    print(output)

    print()
    print("SUMMARY")
    print("-------")
    print("Files discovered       :", total_files)
    print("Text/code files exported:", text_files)
    print("Binary files listed     :", binary_files)
    print("Oversized files skipped :", oversized_files)
    print("Failed files            :", failed_files)

    print()

    return True


def interactive_mode():

    print_banner()

    print("STEP 1 - SOURCE FOLDER")
    print("----------------------")
    print()
    print(
        "Enter the folder that you want to convert "
        "into one Markdown context file."
    )

    print()
    print("Example:")
    print(
        r"C:\Users\rajeshkumar06\OneDrive - Nagarro"
        r"\Documents\Development\pbx ai\710"
        r"\PeaBox_Streamlit_LLM_Workbench_v7_10_0"
    )

    print()

    folder = clean_path(
        input("Enter folder path to analyse: ")
    )

    if not folder:
        print()
        print("No folder entered.")
        print("Nothing to do.")
        return

    root = Path(folder).expanduser().resolve()

    print()
    print("STEP 2 - OUTPUT FILE")
    print("--------------------")
    print()

    default_output = (
        root.parent /
        (
            root.name +
            "_FULL_CONTEXT.md"
        )
    )

    print(
        "Press ENTER to use the default output:"
    )

    print()
    print(default_output)
    print()

    output_value = clean_path(
        input(
            "Enter output Markdown file path "
            "[press ENTER for default]: "
        )
    )

    if output_value:
        output = Path(output_value)

        if output.suffix.lower() != ".md":
            output = output.with_suffix(".md")

    else:
        output = default_output

    print()
    print("STEP 3 - CONFIRMATION")
    print("---------------------")
    print()

    print("Source:")
    print(root)

    print()
    print("Output:")
    print(output)

    print()
    print("Starting export...")
    print()

    export_folder(
        root,
        output
    )


def create_parser():

    help_text = """
FolderContext converts a complete source-code/project folder into
one Markdown file.

INTERACTIVE USE
===============

Run:

    python foldercontext.py

The program will ask:

    Enter folder path to analyse:

Paste your project folder.

Example:

    C:\\Projects\\PeaBox

Then press ENTER.

The program will suggest:

    C:\\Projects\\PeaBox_FULL_CONTEXT.md

Press ENTER to accept it, or enter another output filename.


DIRECT COMMAND-LINE USE
=======================

Example:

    python foldercontext.py "C:\\Projects\\PeaBox"

Specify output:

    python foldercontext.py "C:\\Projects\\PeaBox" "C:\\Exports\\PeaBox.md"


WHAT IS INCLUDED
================

The output contains:

    - project/folder name
    - source folder path
    - complete folder tree
    - filenames
    - relative paths
    - full paths
    - file sizes
    - detected syntax
    - text encoding
    - exact readable file contents
    - export summary


SOURCE CODE
===========

Source and text files are inserted into Markdown code blocks.

Examples:

    Python      -> ```python
    JavaScript  -> ```javascript
    TypeScript  -> ```typescript
    JSON        -> ```json
    HTML        -> ```html
    CSS         -> ```css
    YAML        -> ```yaml
    PowerShell  -> ```powershell


BINARY FILES
============

Binary files are listed but not embedded.

Examples include:

    PDF
    DOCX
    XLSX
    PPTX
    ZIP
    JPG
    PNG
    MP4
    EXE
    DLL


EXCLUDED DIRECTORIES
====================

The following are excluded by default because they can make
the context file extremely large:

    .git
    node_modules
    venv
    .venv
    __pycache__
    build
    dist
    coverage


EXAMPLES
========

Interactive:

    python foldercontext.py

Command line:

    python foldercontext.py "C:\\Projects\\myapp"

Custom output:

    python foldercontext.py "C:\\Projects\\myapp" "myapp_context.md"

Include hidden files:

    python foldercontext.py "C:\\Projects\\myapp" --include-hidden

Change maximum file size:

    python foldercontext.py "C:\\Projects\\myapp" --max-size 25


TYPICAL AI USE
==============

The generated Markdown file can be provided to an AI assistant
as consolidated project context.

This is useful for:

    - code review
    - architecture analysis
    - debugging
    - documentation
    - upgrade planning
    - dependency analysis
    - refactoring
    - migration planning
    - comparing software versions
    - asking an AI assistant to understand an entire codebase
"""

    parser = argparse.ArgumentParser(
        description=(
            "Export an entire project folder into "
            "one Markdown context file."
        ),
        epilog=help_text,
        formatter_class=argparse.RawDescriptionHelpFormatter
    )

    parser.add_argument(
        "folder",
        nargs="?",
        help=(
            "Source folder to analyse. "
            "If omitted, interactive mode starts."
        )
    )

    parser.add_argument(
        "output",
        nargs="?",
        help=(
            "Output Markdown filename. "
            "If omitted, *_FULL_CONTEXT.md is created."
        )
    )

    parser.add_argument(
        "--include-hidden",
        action="store_true",
        help="Include hidden files."
    )

    parser.add_argument(
        "--max-size",
        type=float,
        default=10,
        help=(
            "Maximum individual file size in MB "
            "to embed. Default: 10 MB."
        )
    )

    parser.add_argument(
        "--version",
        action="version",
        version="FolderContext " + VERSION
    )

    return parser


def main():

    parser = create_parser()

    args = parser.parse_args()

    # No folder supplied -> interactive mode
    if not args.folder:

        interactive_mode()

        return

    print_banner()

    root = Path(
        clean_path(args.folder)
    ).expanduser().resolve()

    if args.output:

        output = Path(
            clean_path(args.output)
        ).expanduser()

        if output.suffix.lower() != ".md":
            output = output.with_suffix(".md")

        output = output.resolve()

    else:

        output = (
            root.parent /
            (
                root.name +
                "_FULL_CONTEXT.md"
            )
        )

    export_folder(
        root,
        output,
        include_hidden=args.include_hidden,
        max_size_mb=args.max_size
    )


if __name__ == "__main__":
    main()
