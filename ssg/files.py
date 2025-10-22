"""
File I/O operations using functional patterns.

These functions handle file operations while maintaining functional principles:
- Side effects are isolated and clearly labeled
- Functions return Either for error handling
- Paths and data are immutable
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple, Callable, Iterable
from pathlib import Path
import shutil
from .functional import Either, try_either, fmap, ffilter, curry


@dataclass(frozen=True)
class FileInfo:
    """
    Immutable file information.

    Attributes:
        path: Path to the file
        relative_path: Path relative to base directory
        content: File content (empty string if not loaded)
    """
    path: Path
    relative_path: Path
    content: str = ""

    def with_content(self, new_content: str) -> 'FileInfo':
        """Return new FileInfo with updated content."""
        return FileInfo(
            path=self.path,
            relative_path=self.relative_path,
            content=new_content
        )


def read_file(file_path: Path) -> Either[str, str]:
    """
    Read file content.

    This function has side effects (I/O) but handles errors functionally.

    Args:
        file_path: Path to file

    Returns:
        Either containing error message or file content
    """
    def read():
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()

    return try_either(read)


def write_file(file_path: Path, content: str) -> Either[str, Path]:
    """
    Write content to file.

    Side effect function with functional error handling.

    Args:
        file_path: Path to write to
        content: Content to write

    Returns:
        Either containing error or the file path
    """
    def write():
        # Ensure parent directory exists
        file_path.parent.mkdir(parents=True, exist_ok=True)

        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)

        return file_path

    return try_either(write)


@curry
def write_file_curried(file_path: Path, content: str) -> Either[str, Path]:
    """
    Curried version of write_file for easier composition.

    Example:
        >>> write_to_output = write_file_curried(Path("output"))
        >>> write_to_output("Hello World")
    """
    return write_file(file_path, content)


def ensure_directory(dir_path: Path) -> Either[str, Path]:
    """
    Ensure a directory exists, creating it if necessary.

    Args:
        dir_path: Directory path

    Returns:
        Either containing error or directory path
    """
    def create():
        dir_path.mkdir(parents=True, exist_ok=True)
        return dir_path

    return try_either(create)


def copy_file(src: Path, dst: Path) -> Either[str, Path]:
    """
    Copy a file from source to destination.

    Args:
        src: Source file path
        dst: Destination file path

    Returns:
        Either containing error or destination path
    """
    def copy():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        return dst

    return try_either(copy)


def list_files(directory: Path, pattern: str = "*") -> Either[str, Tuple[Path, ...]]:
    """
    List files in directory matching pattern.

    Args:
        directory: Directory to search
        pattern: Glob pattern (default: all files)

    Returns:
        Either containing error or tuple of file paths
    """
    def list_them():
        return tuple(directory.glob(pattern))

    return try_either(list_them)


def list_files_recursive(directory: Path, pattern: str = "*") -> Either[str, Tuple[Path, ...]]:
    """
    Recursively list files matching pattern.

    Args:
        directory: Directory to search
        pattern: Glob pattern

    Returns:
        Either containing error or tuple of file paths
    """
    def list_them():
        return tuple(directory.rglob(pattern))

    return try_either(list_them)


@curry
def filter_by_extension(extension: str, paths: Iterable[Path]) -> Tuple[Path, ...]:
    """
    Filter paths by file extension.

    Pure function (curried for composition).

    Example:
        >>> markdown_files = filter_by_extension(".md")
        >>> list(markdown_files([Path("a.md"), Path("b.txt")]))
        [Path("a.md")]

    Args:
        extension: File extension (including dot)
        paths: Iterable of paths

    Returns:
        Tuple of paths with matching extension
    """
    return tuple(ffilter(lambda p: p.suffix == extension, paths))


def is_markdown_file(path: Path) -> bool:
    """
    Check if path is a markdown file.

    Pure function.

    Args:
        path: Path to check

    Returns:
        True if markdown file
    """
    return path.suffix in {'.md', '.markdown'}


def is_hidden(path: Path) -> bool:
    """
    Check if path is hidden (starts with dot).

    Pure function.

    Args:
        path: Path to check

    Returns:
        True if hidden
    """
    return path.name.startswith('.')


@curry
def make_relative_to(base: Path, path: Path) -> Path:
    """
    Make path relative to base.

    Pure function (curried).

    Args:
        base: Base directory
        path: Path to make relative

    Returns:
        Relative path
    """
    try:
        return path.relative_to(base)
    except ValueError:
        return path


@curry
def change_extension(new_ext: str, path: Path) -> Path:
    """
    Change file extension.

    Pure function (curried).

    Example:
        >>> to_html = change_extension(".html")
        >>> to_html(Path("file.md"))
        Path("file.html")

    Args:
        new_ext: New extension (with dot)
        path: Path to modify

    Returns:
        Path with new extension
    """
    return path.with_suffix(new_ext)


def get_output_path(source_path: Path, source_dir: Path, output_dir: Path) -> Path:
    """
    Calculate output path for a source file.

    Pure function that:
    1. Makes path relative to source directory
    2. Changes extension to .html
    3. Joins with output directory

    Args:
        source_path: Source file path
        source_dir: Source directory base
        output_dir: Output directory base

    Returns:
        Output file path
    """
    relative = make_relative_to(source_dir, source_path)
    html_path = change_extension(".html", relative)
    return output_dir / html_path


def create_file_info(base_dir: Path, file_path: Path) -> FileInfo:
    """
    Create FileInfo from a file path.

    Args:
        base_dir: Base directory for relative path calculation
        file_path: Absolute file path

    Returns:
        FileInfo object
    """
    relative = make_relative_to(base_dir, file_path)
    return FileInfo(path=file_path, relative_path=relative)


def load_file_content(file_info: FileInfo) -> Either[str, FileInfo]:
    """
    Load content into a FileInfo.

    Args:
        file_info: FileInfo to load content into

    Returns:
        Either containing error or FileInfo with content
    """
    content_either = read_file(file_info.path)
    return content_either.map(lambda content: file_info.with_content(content))


def discover_content_files(content_dir: Path) -> Either[str, Tuple[FileInfo, ...]]:
    """
    Discover all markdown files in content directory.

    Composes several pure functions to:
    1. List files recursively
    2. Filter markdown files
    3. Filter out hidden files
    4. Create FileInfo objects

    Args:
        content_dir: Content directory path

    Returns:
        Either containing error or tuple of FileInfo objects
    """
    files_either = list_files_recursive(content_dir, "*.md")

    return files_either.map(
        lambda files: tuple(
            create_file_info(content_dir, f)
            for f in files
            if is_markdown_file(f) and not is_hidden(f)
        )
    )


def clean_directory(directory: Path) -> Either[str, Path]:
    """
    Remove directory and all contents.

    WARNING: Destructive operation!

    Args:
        directory: Directory to remove

    Returns:
        Either containing error or directory path
    """
    def clean():
        if directory.exists():
            shutil.rmtree(directory)
        return directory

    return try_either(clean)


def copy_directory(src: Path, dst: Path) -> Either[str, Path]:
    """
    Copy entire directory tree.

    Args:
        src: Source directory
        dst: Destination directory

    Returns:
        Either containing error or destination path
    """
    def copy():
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
        return dst

    return try_either(copy)
