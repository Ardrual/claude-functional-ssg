"""
SSG pipeline using functional composition.

This module orchestrates the entire static site generation process
using pure function composition and the Either monad for error handling.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple, Dict, Callable
from pathlib import Path

from .functional import Either, pipe, fmap
from .parser import Document, parse_and_convert, extract_template
from .template import Template, load_template_content, render_document
from .files import (
    FileInfo,
    read_file,
    write_file,
    discover_content_files,
    get_output_path,
    load_file_content,
    copy_directory,
    ensure_directory
)


@dataclass(frozen=True)
class SiteConfig:
    """
    Immutable site configuration.

    Attributes:
        content_dir: Directory containing markdown files
        template_dir: Directory containing templates
        static_dir: Directory containing static assets
        output_dir: Directory for generated site
        default_template: Default template name
    """
    content_dir: Path
    template_dir: Path
    static_dir: Path
    output_dir: Path
    default_template: str = "base"


@dataclass(frozen=True)
class ProcessedFile:
    """
    Represents a file that has been processed through the pipeline.

    Attributes:
        document: Processed document
        output_path: Where to write the output
        template_name: Template to use
    """
    document: Document
    output_path: Path
    template_name: str


def load_template(template_dir: Path, template_name: str) -> Either[str, Template]:
    """
    Load a template from the template directory.

    Args:
        template_dir: Template directory path
        template_name: Template name (without extension)

    Returns:
        Either containing error or Template
    """
    template_path = template_dir / f"{template_name}.html"
    return read_file(template_path).map(
        lambda content: load_template_content(content, template_name)
    )


def load_all_templates(template_dir: Path) -> Either[str, Dict[str, Template]]:
    """
    Load all templates from template directory.

    Args:
        template_dir: Template directory path

    Returns:
        Either containing error or dictionary of templates
    """
    def load():
        templates = {}
        for template_file in template_dir.glob("*.html"):
            template_name = template_file.stem
            content = read_file(template_file).get_or("")
            if content:
                templates[template_name] = load_template_content(content, template_name)
        return templates

    from .functional import try_either
    return try_either(load)


def process_file_info(
    file_info: FileInfo,
    config: SiteConfig
) -> Either[str, ProcessedFile]:
    """
    Process a FileInfo through the parsing pipeline.

    This function composes several transformations:
    1. Load file content
    2. Parse markdown and convert to HTML
    3. Determine output path
    4. Determine template

    Args:
        file_info: FileInfo to process
        config: Site configuration

    Returns:
        Either containing error or ProcessedFile
    """
    # Load content
    content_either = read_file(file_info.path)

    # Parse and convert to HTML
    doc_either = content_either.flat_map(
        lambda content: parse_and_convert(content, str(file_info.path))
    )

    # Calculate output path
    output_path = get_output_path(
        file_info.path,
        config.content_dir,
        config.output_dir
    )

    # Create ProcessedFile
    return doc_either.map(
        lambda doc: ProcessedFile(
            document=doc,
            output_path=output_path,
            template_name=extract_template(doc, config.default_template)
        )
    )


def render_processed_file(
    processed: ProcessedFile,
    templates: Dict[str, Template]
) -> Either[str, Tuple[Path, str]]:
    """
    Render a processed file using its template.

    Args:
        processed: ProcessedFile to render
        templates: Available templates

    Returns:
        Either containing error or (output_path, rendered_html) tuple
    """
    # Get the template
    template = templates.get(
        processed.template_name,
        templates.get('base')
    )

    if not template:
        return Either.left(f"Template not found: {processed.template_name}")

    # Render the document
    rendered = render_document(template, processed.document)

    return Either.right((processed.output_path, rendered))


def write_rendered_file(output_path: Path, content: str) -> Either[str, Path]:
    """
    Write rendered content to output file.

    Args:
        output_path: Where to write
        content: What to write

    Returns:
        Either containing error or output path
    """
    return write_file(output_path, content)


def process_single_file(
    file_info: FileInfo,
    config: SiteConfig,
    templates: Dict[str, Template]
) -> Either[str, Path]:
    """
    Complete pipeline for a single file.

    Composes the entire process:
    file_info → parse → render → write

    Args:
        file_info: File to process
        config: Site configuration
        templates: Available templates

    Returns:
        Either containing error or output path
    """
    # Process the file
    processed_either = process_file_info(file_info, config)

    # Render it
    rendered_either = processed_either.flat_map(
        lambda p: render_processed_file(p, templates)
    )

    # Write it
    return rendered_either.flat_map(
        lambda pair: write_rendered_file(pair[0], pair[1])
    )


def build_site(config: SiteConfig) -> Either[str, Tuple[Path, ...]]:
    """
    Build the entire site.

    This is the main pipeline that:
    1. Discovers all content files
    2. Loads all templates
    3. Processes each file through the pipeline
    4. Copies static assets
    5. Returns list of generated files

    Args:
        config: Site configuration

    Returns:
        Either containing error or tuple of output paths
    """
    # Ensure output directory exists
    ensure_result = ensure_directory(config.output_dir)
    if ensure_result.is_left():
        return ensure_result

    # Discover content files
    files_either = discover_content_files(config.content_dir)
    if files_either.is_left():
        return files_either

    # Load templates
    templates_either = load_all_templates(config.template_dir)
    if templates_either.is_left():
        return templates_either

    files = files_either.get_or(())
    templates = templates_either.get_or({})

    # Process all files
    results = []
    errors = []

    for file_info in files:
        result = process_single_file(file_info, config, templates)
        if result.is_right():
            results.append(result.get_or(None))
        else:
            errors.append(result.get_or("Unknown error"))

    # Copy static files if directory exists
    if config.static_dir.exists():
        static_output = config.output_dir / "static"
        copy_result = copy_directory(config.static_dir, static_output)
        if copy_result.is_left():
            errors.append(f"Failed to copy static files: {copy_result.get_or('')}")

    # Return results or first error
    if errors:
        return Either.left(f"Build completed with errors: {'; '.join(errors)}")

    return Either.right(tuple(results))


def create_default_config(base_path: Path = None) -> SiteConfig:
    """
    Create default site configuration.

    Pure function with sensible defaults.

    Args:
        base_path: Base directory (defaults to current directory)

    Returns:
        SiteConfig with default paths
    """
    if base_path is None:
        base_path = Path.cwd()

    return SiteConfig(
        content_dir=base_path / "content",
        template_dir=base_path / "templates",
        static_dir=base_path / "static",
        output_dir=base_path / "output",
        default_template="base"
    )


# Functional helpers for common operations
def count_documents(files: Tuple[FileInfo, ...]) -> int:
    """Count number of documents (pure function)."""
    return len(files)


def group_by_directory(files: Tuple[FileInfo, ...]) -> Dict[Path, Tuple[FileInfo, ...]]:
    """
    Group files by their parent directory.

    Pure function.

    Args:
        files: Files to group

    Returns:
        Dictionary mapping directories to files
    """
    groups = {}
    for file_info in files:
        parent = file_info.path.parent
        if parent not in groups:
            groups[parent] = []
        groups[parent].append(file_info)

    # Convert lists to tuples (immutable)
    return {k: tuple(v) for k, v in groups.items()}


def create_build_summary(
    input_files: Tuple[FileInfo, ...],
    output_files: Tuple[Path, ...]
) -> Dict[str, any]:
    """
    Create a build summary.

    Pure function.

    Args:
        input_files: Input files processed
        output_files: Output files generated

    Returns:
        Summary dictionary
    """
    return {
        'input_count': len(input_files),
        'output_count': len(output_files),
        'success': len(input_files) == len(output_files),
        'groups': group_by_directory(input_files)
    }
