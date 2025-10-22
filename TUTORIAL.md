# Functional SSG Tutorial

This tutorial walks you through the functional programming concepts used in this static site generator.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Core Functional Concepts](#core-functional-concepts)
3. [Code Walkthrough](#code-walkthrough)
4. [Extending the SSG](#extending-the-ssg)

## Getting Started

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Build the site
python build.py

# Serve locally
cd output
python -m http.server 8000
```

Visit http://localhost:8000 to see your site!

## Core Functional Concepts

### 1. Pure Functions

Every transformation in this SSG is a pure function:

```python
# ssg/parser.py
def markdown_to_html(md_content: str) -> str:
    """Always returns the same HTML for the same markdown."""
    md = markdown.Markdown(extensions=['extra', 'codehilite', 'toc'])
    return md.convert(md_content)
```

**Benefits:**
- Predictable output
- Easy to test
- Can be cached
- Safe for parallel processing

### 2. Immutable Data Structures

All data classes use `frozen=True`:

```python
@dataclass(frozen=True)
class Document:
    content: str
    metadata: Dict[str, Any]
    source_path: str = ""

    def with_content(self, new_content: str) -> 'Document':
        """Returns NEW document instead of modifying."""
        return Document(
            content=new_content,
            metadata=self.metadata,
            source_path=self.source_path
        )
```

**Benefits:**
- No accidental mutations
- Thread-safe by default
- Easier to reason about
- Enables time-travel debugging

### 3. Function Composition

Build complex operations from simple functions:

```python
# ssg/parser.py
from ssg.functional import pipe

parse_and_convert = pipe(
    parse_document,           # Step 1: Parse markdown + front matter
    convert_document_to_html, # Step 2: Convert to HTML
    enrich_metadata          # Step 3: Add computed metadata
)
```

**Benefits:**
- Readable pipeline
- Easy to add/remove steps
- Each step tested independently
- Clear data flow

### 4. The Either Monad

Handle errors functionally without try/except:

```python
# ssg/files.py
def read_file(file_path: Path) -> Either[str, str]:
    """Returns Either error message OR file content."""
    def read():
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    return try_either(read)

# Usage
result = read_file(path)\
    .map(parse_content)\
    .map(convert_to_html)\
    .get_or("Default content")
```

**Benefits:**
- Explicit error handling
- Chain operations safely
- No hidden exceptions
- Type-safe

### 5. Currying

Transform multi-argument functions for partial application:

```python
# ssg/functional.py
@curry
def fmap(func: Callable[[A], B], iterable: Iterable[A]) -> map:
    return map(func, iterable)

# Usage
double = lambda x: x * 2
double_all = fmap(double)  # Partially applied

result = double_all([1, 2, 3])  # [2, 4, 6]
```

**Benefits:**
- Reusable transformations
- Point-free style
- Easy composition
- Flexible APIs

## Code Walkthrough

### How a File Becomes HTML

Let's trace a single file through the pipeline:

```
content/posts/hello.md
    ↓
1. discover_content_files() → FileInfo
    ↓
2. process_file_info() → ProcessedFile
    ↓
3. render_processed_file() → (Path, HTML)
    ↓
4. write_rendered_file() → Path
    ↓
output/posts/hello.html
```

#### Step 1: Discovery

```python
# ssg/files.py
def discover_content_files(content_dir: Path) -> Either[str, Tuple[FileInfo, ...]]:
    files_either = list_files_recursive(content_dir, "*.md")

    return files_either.map(
        lambda files: tuple(
            create_file_info(content_dir, f)
            for f in files
            if is_markdown_file(f) and not is_hidden(f)
        )
    )
```

**Functional aspects:**
- Returns Either for error handling
- Filters with pure predicates
- Returns immutable tuple
- No side effects

#### Step 2: Parsing

```python
# ssg/parser.py
def parse_and_convert(content: str, source_path: str) -> Either[str, Document]:
    # Parse the document
    doc_either = parse_document(content, source_path)

    # Chain transformations using Either.map
    return doc_either.map(
        pipe(
            convert_document_to_html,
            enrich_metadata
        )
    )
```

**Functional aspects:**
- Function composition with `pipe`
- Either monad for error propagation
- Pure transformations
- Immutable Document objects

#### Step 3: Template Rendering

```python
# ssg/template.py
def render_document(template: Template, doc: Document) -> str:
    context = document_to_context(doc)
    return render_template(template, context)
```

**Functional aspects:**
- Pure function (same inputs → same output)
- No template caching (stateless)
- Simple string substitution

#### Step 4: Writing Output

```python
# ssg/files.py
def write_file(file_path: Path, content: str) -> Either[str, Path]:
    def write():
        file_path.parent.mkdir(parents=True, exist_ok=True)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return file_path

    return try_either(write)
```

**Functional aspects:**
- Side effect isolated in inner function
- Returns Either for error handling
- Ensures directories exist (idempotent)

### The Complete Pipeline

```python
# ssg/pipeline.py
def build_site(config: SiteConfig) -> Either[str, Tuple[Path, ...]]:
    # All of these are pure functions or return Either
    ensure_directory(config.output_dir)
    files = discover_content_files(config.content_dir)
    templates = load_all_templates(config.template_dir)

    # Process each file through the pipeline
    results = [
        process_single_file(file_info, config, templates)
        for file_info in files
    ]

    # Copy static assets
    copy_directory(config.static_dir, config.output_dir / "static")

    return Either.right(tuple(results))
```

## Extending the SSG

### Add a New Transformation

Let's add a word count filter:

```python
# ssg/parser.py
def add_reading_time(doc: Document) -> Document:
    """Add estimated reading time to metadata."""
    words = doc.metadata.get('word_count', 0)
    minutes = max(1, words // 200)  # ~200 words per minute

    return doc.with_metadata(reading_time=f"{minutes} min read")

# Update the pipeline
parse_and_convert = pipe(
    convert_document_to_html,
    enrich_metadata,
    add_reading_time  # New step!
)
```

### Add Custom Template Variables

```python
# ssg/template.py
def document_to_context(doc: Document) -> Dict[str, Any]:
    return {
        'content': doc.content,
        'title': doc.metadata.get('title', 'Untitled'),
        'date': doc.metadata.get('date', ''),
        'reading_time': doc.metadata.get('reading_time', ''),  # New!
        **doc.metadata
    }
```

Then use in templates:

```html
<div class="meta">
    <time>{{ date }}</time>
    <span>{{ reading_time }}</span>
</div>
```

### Add Syntax Highlighting

Update the markdown converter:

```python
def markdown_to_html(md_content: str) -> str:
    md = markdown.Markdown(
        extensions=[
            'extra',
            'codehilite',
            'toc',
            'fenced_code',      # New!
            'tables'            # New!
        ]
    )
    return md.convert(md_content)
```

## Advanced Patterns

### Parallel Processing

Since all functions are pure, we can process files in parallel:

```python
from concurrent.futures import ThreadPoolExecutor

def build_site_parallel(config: SiteConfig):
    files = discover_content_files(config.content_dir).get_or(())
    templates = load_all_templates(config.template_dir).get_or({})

    with ThreadPoolExecutor() as executor:
        results = executor.map(
            lambda f: process_single_file(f, config, templates),
            files
        )

    return tuple(results)
```

This works because:
- No shared mutable state
- Each function is independent
- No race conditions

### Composing Pipelines

Create custom build pipelines:

```python
from ssg.functional import pipe

# Blog pipeline
blog_pipeline = pipe(
    parse_and_convert,
    add_reading_time,
    add_related_posts,
    add_tags
)

# Documentation pipeline
docs_pipeline = pipe(
    parse_and_convert,
    generate_toc,
    add_navigation,
    add_code_examples
)
```

## Best Practices

1. **Keep functions pure** - Isolate side effects
2. **Use immutable data** - Create new objects instead of modifying
3. **Compose small functions** - Build complex from simple
4. **Handle errors with Either** - Avoid exceptions in business logic
5. **Use type hints** - Make intentions clear
6. **Test each function** - Pure functions are trivial to test

## Testing Example

```python
# test_parser.py
def test_split_front_matter():
    content = """---
title: Hello
---
Body content"""

    front, body = split_front_matter(content)

    assert "title: Hello" in front
    assert body.strip() == "Body content"

# Pure functions = easy tests!
```

## Conclusion

This SSG demonstrates that functional programming in Python:

- Is practical for real applications
- Makes code more maintainable
- Enables safer concurrency
- Improves testability
- Clarifies data flow

Explore the code, experiment with modifications, and see how functional patterns make complex systems simpler!
