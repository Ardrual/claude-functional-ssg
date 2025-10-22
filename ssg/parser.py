"""
Markdown and front matter parsing using functional patterns.

All functions are pure and work with immutable data structures.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Any, Tuple
import re
import yaml
import markdown
from .functional import Either, try_either, pipe


@dataclass(frozen=True)
class Document:
    """
    Immutable document representation.

    Attributes:
        content: The main content (markdown or HTML)
        metadata: Front matter data (title, date, etc.)
        source_path: Original file path
    """
    content: str
    metadata: Dict[str, Any]
    source_path: str = ""

    def with_content(self, new_content: str) -> 'Document':
        """Return a new Document with updated content (immutability)."""
        return Document(
            content=new_content,
            metadata=self.metadata,
            source_path=self.source_path
        )

    def with_metadata(self, **updates) -> 'Document':
        """Return a new Document with updated metadata."""
        return Document(
            content=self.content,
            metadata={**self.metadata, **updates},
            source_path=self.source_path
        )


def split_front_matter(raw_content: str) -> Tuple[str, str]:
    """
    Split content into front matter and body.

    Pure function: same input always produces same output.

    Example:
        >>> content = "---\\ntitle: Hello\\n---\\nBody"
        >>> front, body = split_front_matter(content)
        >>> front
        'title: Hello'
        >>> body
        'Body'

    Args:
        raw_content: Raw file content with optional front matter

    Returns:
        Tuple of (front_matter_yaml, body_content)
    """
    # Front matter pattern: --- at start, YAML content, ---, then body
    pattern = r'^---\s*\n(.*?)\n---\s*\n(.*)$'
    match = re.match(pattern, raw_content.strip(), re.DOTALL)

    if match:
        return match.group(1), match.group(2)

    # No front matter found
    return "", raw_content


def parse_yaml_front_matter(yaml_str: str) -> Either[str, Dict[str, Any]]:
    """
    Parse YAML front matter string into dictionary.

    Pure function with error handling via Either monad.

    Args:
        yaml_str: YAML string to parse

    Returns:
        Either containing error message (Left) or parsed dict (Right)
    """
    if not yaml_str.strip():
        return Either.right({})

    return try_either(lambda: yaml.safe_load(yaml_str))


def markdown_to_html(md_content: str) -> str:
    """
    Convert markdown to HTML.

    Pure function using the markdown library.

    Args:
        md_content: Markdown string

    Returns:
        HTML string
    """
    md = markdown.Markdown(extensions=['extra', 'codehilite', 'toc'])
    return md.convert(md_content)


def parse_document(content: str, source_path: str = "") -> Either[str, Document]:
    """
    Parse raw content into a Document.

    This is a pure function that composes several parsing steps:
    1. Split front matter from body
    2. Parse YAML metadata
    3. Convert markdown to HTML
    4. Create immutable Document

    Args:
        content: Raw file content
        source_path: Path to source file (for reference)

    Returns:
        Either containing error or Document
    """
    # Split front matter and body
    front_matter, body = split_front_matter(content)

    # Parse front matter into metadata
    metadata_either = parse_yaml_front_matter(front_matter)

    # Use Either monad to handle potential parsing errors
    return metadata_either.map(
        lambda metadata: Document(
            content=body.strip(),
            metadata=metadata,
            source_path=source_path
        )
    )


def convert_document_to_html(doc: Document) -> Document:
    """
    Convert a Document's markdown content to HTML.

    Pure function: creates new Document with HTML content.

    Args:
        doc: Document with markdown content

    Returns:
        New Document with HTML content
    """
    html_content = markdown_to_html(doc.content)
    return doc.with_content(html_content)


def enrich_metadata(doc: Document) -> Document:
    """
    Add computed metadata fields.

    Pure function that enriches document metadata with:
    - word_count: Number of words in content
    - excerpt: First 200 characters

    Args:
        doc: Document to enrich

    Returns:
        New Document with enriched metadata
    """
    word_count = len(doc.content.split())
    excerpt = doc.content[:200] + "..." if len(doc.content) > 200 else doc.content

    return doc.with_metadata(
        word_count=word_count,
        excerpt=excerpt
    )


# Composed parser using pipe for readability
def parse_and_convert(content: str, source_path: str = "") -> Either[str, Document]:
    """
    Complete parsing pipeline: parse → convert to HTML → enrich.

    This demonstrates function composition in action.

    Args:
        content: Raw file content
        source_path: Source file path

    Returns:
        Either containing error or fully processed Document
    """
    # Parse the document first
    doc_either = parse_document(content, source_path)

    # Chain transformations using map (maintains Either context)
    return doc_either.map(
        pipe(
            convert_document_to_html,
            enrich_metadata
        )
    )


def extract_title(doc: Document) -> str:
    """
    Extract title from document metadata or generate from path.

    Pure function with fallback logic.

    Args:
        doc: Document

    Returns:
        Title string
    """
    if 'title' in doc.metadata:
        return doc.metadata['title']

    # Generate title from source path
    if doc.source_path:
        import os
        filename = os.path.basename(doc.source_path)
        # Remove extension and convert to title case
        title = os.path.splitext(filename)[0].replace('-', ' ').replace('_', ' ')
        return title.title()

    return "Untitled"


def extract_date(doc: Document) -> str:
    """
    Extract date from metadata or return empty string.

    Pure function.

    Args:
        doc: Document

    Returns:
        Date string or empty string
    """
    return doc.metadata.get('date', '')


def extract_template(doc: Document, default: str = 'base') -> str:
    """
    Extract template name from metadata with default fallback.

    Pure function.

    Args:
        doc: Document
        default: Default template name

    Returns:
        Template name
    """
    return doc.metadata.get('template', default)
