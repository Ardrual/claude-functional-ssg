"""
Functional Static Site Generator

A demonstration of functional programming principles in Python
through building a practical static site generator.
"""

from .functional import (
    compose,
    pipe,
    curry,
    fmap,
    ffilter,
    freduce,
    Maybe,
    Either
)

from .parser import (
    Document,
    parse_document,
    parse_and_convert,
    convert_document_to_html
)

from .template import (
    Template,
    render_template,
    render_document,
    apply_template
)

from .files import (
    FileInfo,
    read_file,
    write_file,
    discover_content_files
)

from .pipeline import (
    SiteConfig,
    build_site,
    create_default_config
)

__version__ = "1.0.0"

__all__ = [
    # Functional utilities
    'compose',
    'pipe',
    'curry',
    'fmap',
    'ffilter',
    'freduce',
    'Maybe',
    'Either',

    # Parser
    'Document',
    'parse_document',
    'parse_and_convert',
    'convert_document_to_html',

    # Templates
    'Template',
    'render_template',
    'render_document',
    'apply_template',

    # Files
    'FileInfo',
    'read_file',
    'write_file',
    'discover_content_files',

    # Pipeline
    'SiteConfig',
    'build_site',
    'create_default_config',
]
