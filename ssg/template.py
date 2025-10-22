"""
Template rendering using functional patterns.

Simple templating system that uses string substitution with {{ variable }} syntax.
All functions are pure.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Any, Callable
import re
from .functional import Either, try_either, curry
from .parser import Document


@dataclass(frozen=True)
class Template:
    """
    Immutable template representation.

    Attributes:
        content: Template string with {{ variable }} placeholders
        name: Template name
    """
    content: str
    name: str = ""


def load_template_content(template_str: str, name: str = "") -> Template:
    """
    Create a Template from a string.

    Pure function.

    Args:
        template_str: Template content
        name: Template name

    Returns:
        Template object
    """
    return Template(content=template_str, name=name)


def extract_variables(template_content: str) -> tuple:
    """
    Extract all variable names from template.

    Pure function that finds all {{ variable }} patterns.

    Example:
        >>> extract_variables("Hello {{ name }}, today is {{ day }}")
        ('name', 'day')

    Args:
        template_content: Template string

    Returns:
        Tuple of variable names
    """
    pattern = r'\{\{\s*(\w+)\s*\}\}'
    matches = re.findall(pattern, template_content)
    return tuple(matches)


@curry
def substitute(template_str: str, context: Dict[str, Any]) -> str:
    """
    Replace template variables with values from context.

    Pure function using currying for flexible composition.

    Example:
        >>> template = "Hello {{ name }}"
        >>> substitute(template, {"name": "World"})
        'Hello World'
        >>> render_greeting = substitute("Hello {{ name }}")
        >>> render_greeting({"name": "Alice"})
        'Hello Alice'

    Args:
        template_str: Template string
        context: Dictionary of variable values

    Returns:
        Rendered string
    """
    def replace_var(match):
        var_name = match.group(1).strip()
        value = context.get(var_name, f"{{{{ {var_name} }}}}")
        return str(value)

    pattern = r'\{\{\s*(\w+)\s*\}\}'
    return re.sub(pattern, replace_var, template_str)


def document_to_context(doc: Document) -> Dict[str, Any]:
    """
    Convert a Document to a template context dictionary.

    Pure function that extracts renderable values from a document.

    Args:
        doc: Document to convert

    Returns:
        Context dictionary
    """
    return {
        'content': doc.content,
        'title': doc.metadata.get('title', 'Untitled'),
        'date': doc.metadata.get('date', ''),
        **doc.metadata  # Include all metadata
    }


def render_template(template: Template, context: Dict[str, Any]) -> str:
    """
    Render a template with the given context.

    Pure function.

    Args:
        template: Template to render
        context: Context variables

    Returns:
        Rendered string
    """
    return substitute(template.content, context)


def render_document(template: Template, doc: Document) -> str:
    """
    Render a document using a template.

    Pure function combining document_to_context and render_template.

    Args:
        template: Template to use
        doc: Document to render

    Returns:
        Rendered HTML string
    """
    context = document_to_context(doc)
    return render_template(template, context)


@curry
def apply_template(template: Template, doc: Document) -> Document:
    """
    Apply a template to a document and return new document with rendered content.

    Curried pure function useful for mapping over collections.

    Args:
        template: Template to apply
        doc: Document to render

    Returns:
        New Document with rendered HTML content
    """
    rendered = render_document(template, doc)
    return doc.with_content(rendered)


def create_context(**kwargs) -> Dict[str, Any]:
    """
    Create a context dictionary from keyword arguments.

    Pure function for convenient context creation.

    Example:
        >>> ctx = create_context(name="Alice", age=30)
        >>> ctx
        {'name': 'Alice', 'age': 30}

    Returns:
        Context dictionary
    """
    return dict(kwargs)


def merge_contexts(*contexts: Dict[str, Any]) -> Dict[str, Any]:
    """
    Merge multiple context dictionaries (later ones override earlier).

    Pure function.

    Example:
        >>> ctx1 = {"name": "Alice", "age": 30}
        >>> ctx2 = {"age": 31, "city": "NYC"}
        >>> merge_contexts(ctx1, ctx2)
        {'name': 'Alice', 'age': 31, 'city': 'NYC'}

    Args:
        *contexts: Context dictionaries to merge

    Returns:
        Merged context dictionary
    """
    result = {}
    for ctx in contexts:
        result = {**result, **ctx}
    return result


def add_context(doc: Document, **extra_context) -> Document:
    """
    Add extra context variables to a document's metadata.

    Pure function that returns a new document.

    Args:
        doc: Document to enhance
        **extra_context: Additional context variables

    Returns:
        New Document with enhanced metadata
    """
    return doc.with_metadata(**extra_context)


# Higher-order function for creating template renderers
def make_renderer(template_str: str) -> Callable[[Dict[str, Any]], str]:
    """
    Create a renderer function from a template string.

    This is a higher-order function that returns a specialized renderer.

    Example:
        >>> render_greeting = make_renderer("Hello {{ name }}!")
        >>> render_greeting({"name": "World"})
        'Hello World!'

    Args:
        template_str: Template string

    Returns:
        Function that renders the template with a given context
    """
    template = load_template_content(template_str)
    return lambda context: render_template(template, context)


# Template inheritance helpers
def wrap_in_layout(layout_template: Template, content_var: str = "content") -> Callable[[str], str]:
    """
    Create a function that wraps content in a layout template.

    Higher-order function for template composition.

    Args:
        layout_template: The layout template
        content_var: Variable name for content in layout

    Returns:
        Function that wraps content in the layout
    """
    def wrapper(content: str) -> str:
        context = {content_var: content}
        return render_template(layout_template, context)

    return wrapper


@curry
def nest_templates(outer: Template, inner: Template, doc: Document) -> str:
    """
    Render document with inner template, then wrap in outer template.

    Curried function for template nesting/inheritance.

    Args:
        outer: Outer/layout template
        inner: Inner/page template
        doc: Document to render

    Returns:
        Rendered content with nested templates
    """
    # Render with inner template first
    inner_rendered = render_document(inner, doc)

    # Create context with inner content
    context = document_to_context(doc)
    context['content'] = inner_rendered

    # Render with outer template
    return render_template(outer, context)
