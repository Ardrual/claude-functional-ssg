# Architecture Overview

This document explains the architecture of the Functional SSG and how functional programming principles are applied throughout.

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         Build Pipeline                           │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
         ┌────────────────────────────────────────┐
         │  discover_content_files()              │
         │  Returns: Either[Error, Tuple[Files]]  │
         └────────────────────────────────────────┘
                              │
                              ▼
         ┌────────────────────────────────────────┐
         │  load_all_templates()                  │
         │  Returns: Either[Error, Dict[Templates]]│
         └────────────────────────────────────────┘
                              │
                              ▼
    ┌────────────────────────────────────────────────┐
    │  For each file:                                 │
    │  process_single_file()                          │
    │    ├─ process_file_info()                       │
    │    │   ├─ read_file()                           │
    │    │   ├─ parse_and_convert()                   │
    │    │   │   ├─ split_front_matter()              │
    │    │   │   ├─ parse_yaml_front_matter()         │
    │    │   │   ├─ markdown_to_html()                │
    │    │   │   └─ enrich_metadata()                 │
    │    │   └─ calculate_output_path()               │
    │    ├─ render_processed_file()                   │
    │    │   ├─ document_to_context()                 │
    │    │   └─ render_template()                     │
    │    └─ write_rendered_file()                     │
    └────────────────────────────────────────────────┘
                              │
                              ▼
         ┌────────────────────────────────────────┐
         │  copy_directory(static → output)       │
         └────────────────────────────────────────┘
                              │
                              ▼
         ┌────────────────────────────────────────┐
         │  Returns: Either[Error, Tuple[Paths]]  │
         └────────────────────────────────────────┘
```

## Module Breakdown

### 1. ssg/functional.py (325 lines)

**Purpose**: Core functional programming utilities

**Key Components**:

- **Function Composition**
  - `compose()` - Right-to-left composition
  - `pipe()` - Left-to-right composition (more intuitive)

- **Currying & Partial Application**
  - `curry()` - Decorator for automatic currying
  - `apply()` - Point-free application

- **Functional List Operations**
  - `fmap()` - Curried map (lazy)
  - `ffilter()` - Curried filter (lazy)
  - `freduce()` - Curried reduce
  - `flatten()` - Flatten one level

- **Monads**
  - `Maybe` - Handle optional values
  - `Either` - Handle errors functionally
  - `try_either()` - Convert exceptions to Either

**Functional Principles**:
- ✅ All functions are pure
- ✅ Generic type support with TypeVar
- ✅ Lazy evaluation with generators
- ✅ No mutable state

### 2. ssg/parser.py (265 lines)

**Purpose**: Parse markdown with YAML front matter

**Key Components**:

- **Immutable Data**
  ```python
  @dataclass(frozen=True)
  class Document:
      content: str
      metadata: Dict[str, Any]
      source_path: str
  ```

- **Pure Transformations**
  - `split_front_matter()` - Parse front matter
  - `parse_yaml_front_matter()` - YAML to dict
  - `markdown_to_html()` - Markdown conversion
  - `enrich_metadata()` - Add computed fields

- **Composed Pipeline**
  ```python
  parse_and_convert = pipe(
      parse_document,
      convert_document_to_html,
      enrich_metadata
  )
  ```

**Functional Principles**:
- ✅ Immutable Document class
- ✅ Pure functions throughout
- ✅ Either monad for error handling
- ✅ Function composition for pipeline

### 3. ssg/template.py (292 lines)

**Purpose**: Template rendering with variable substitution

**Key Components**:

- **Immutable Template**
  ```python
  @dataclass(frozen=True)
  class Template:
      content: str
      name: str
  ```

- **Pure Rendering**
  - `substitute()` - Curried string substitution
  - `render_template()` - Render with context
  - `render_document()` - Document to HTML

- **Higher-Order Functions**
  - `make_renderer()` - Create custom renderers
  - `wrap_in_layout()` - Template composition
  - `nest_templates()` - Template inheritance

**Functional Principles**:
- ✅ Pure template rendering
- ✅ Curried functions for flexibility
- ✅ Higher-order functions for customization
- ✅ No template caching (stateless)

### 4. ssg/files.py (377 lines)

**Purpose**: File I/O with functional error handling

**Key Components**:

- **Immutable File Info**
  ```python
  @dataclass(frozen=True)
  class FileInfo:
      path: Path
      relative_path: Path
      content: str
  ```

- **Safe I/O**
  - `read_file()` - Returns Either
  - `write_file()` - Returns Either
  - `copy_file()` - Returns Either

- **Pure Path Operations**
  - `filter_by_extension()` - Curried filter
  - `change_extension()` - Curried path transform
  - `get_output_path()` - Calculate output location

**Functional Principles**:
- ✅ Side effects isolated
- ✅ Either monad for error handling
- ✅ Curried functions for composition
- ✅ Immutable file representations

### 5. ssg/pipeline.py (358 lines)

**Purpose**: Orchestrate the entire build process

**Key Components**:

- **Immutable Config**
  ```python
  @dataclass(frozen=True)
  class SiteConfig:
      content_dir: Path
      template_dir: Path
      static_dir: Path
      output_dir: Path
      default_template: str
  ```

- **Processing Pipeline**
  - `process_file_info()` - Parse single file
  - `render_processed_file()` - Apply template
  - `process_single_file()` - Complete file pipeline
  - `build_site()` - Build entire site

**Functional Principles**:
- ✅ Immutable configuration
- ✅ Composed transformations
- ✅ Either monad throughout
- ✅ No global state

## Data Flow

### Immutable Data Structures

All data flows through immutable structures:

```
FileInfo (immutable)
    ↓
Document (immutable)
    ↓
ProcessedFile (immutable)
    ↓
(output_path, html_content)
    ↓
Output File
```

### Error Handling Flow

Errors propagate through Either monad:

```python
read_file(path)                    # Either[Error, String]
    .flat_map(parse_content)       # Either[Error, Document]
    .map(render_template)          # Either[Error, HTML]
    .flat_map(write_output)        # Either[Error, Path]
    .get_or_else(handle_error)     # Path or error handling
```

## Functional Patterns Used

### 1. Pure Functions

Every transformation is deterministic:

```python
# Always same output for same input
html = markdown_to_html("# Hello")  # Always "<h1>Hello</h1>"
```

### 2. Immutability

No data is ever modified:

```python
doc = Document(content="old", metadata={})
new_doc = doc.with_content("new")  # Creates NEW document
# doc is unchanged
```

### 3. Function Composition

Build complex from simple:

```python
parse_and_convert = pipe(
    step1,
    step2,
    step3
)
```

### 4. Higher-Order Functions

Functions as values:

```python
def make_transformer(prefix):
    return lambda x: f"{prefix}: {x}"

transform = make_transformer("Title")
```

### 5. Currying

Partial application for reuse:

```python
@curry
def add(a, b, c):
    return a + b + c

add_5 = add(2)(3)  # Partially applied
result = add_5(10)  # 15
```

### 6. Monadic Error Handling

Chain operations safely:

```python
result = operation1()\
    .flat_map(operation2)\
    .map(operation3)\
    .get_or(default)
```

## Benefits Achieved

### 1. Testability

Pure functions are trivial to test:

```python
def test_markdown_to_html():
    assert markdown_to_html("# Test") == "<h1>Test</h1>"
    # No setup, no teardown, no mocks
```

### 2. Predictability

Same inputs always produce same outputs:

```python
# Always same result
result1 = parse_and_convert(content, path)
result2 = parse_and_convert(content, path)
assert result1 == result2
```

### 3. Composability

Easy to extend with new transformations:

```python
# Add new step to pipeline
enhanced_pipeline = pipe(
    parse_and_convert,
    add_reading_time,    # New!
    add_related_posts    # New!
)
```

### 4. Concurrency Safety

Pure functions can run in parallel:

```python
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor() as executor:
    results = executor.map(process_file, files)
    # No race conditions!
```

### 5. Debugging

Easy to trace data flow:

```python
result = pipe(
    lambda x: (print(f"After step 1: {x}"), x)[1],
    step2,
    lambda x: (print(f"After step 2: {x}"), x)[1],
    step3
)(input_data)
```

## Performance Characteristics

### Lazy Evaluation

Using generators for efficiency:

```python
# Not computed until needed
files = fmap(transform, huge_list)  # Returns generator
first_ten = list(itertools.islice(files, 10))
```

### Memory Efficiency

Immutable doesn't mean inefficient:

```python
# Only changed fields are new, rest are shared references
doc2 = doc1.with_metadata(new_field="value")
# doc1.content and doc2.content point to same string
```

### Computational Complexity

- **Discovery**: O(n) where n = number of files
- **Parsing**: O(m) where m = content size
- **Rendering**: O(t) where t = template size
- **Overall**: O(n * (m + t))

Can be parallelized to: O((n * (m + t)) / cores)

## Extension Points

### Add New Transformation

```python
def my_transform(doc: Document) -> Document:
    # Your pure transformation
    return doc.with_metadata(custom_field="value")

# Add to pipeline
pipeline = pipe(
    parse_and_convert,
    my_transform  # Added!
)
```

### Add New Template Filter

```python
@curry
def custom_filter(pattern: str, text: str) -> str:
    # Pure string transformation
    return transform(pattern, text)

# Use in rendering
filtered = custom_filter("pattern", content)
```

### Add Custom Error Handling

```python
result = build_site(config)\
    .map_left(log_error)\
    .get_or_else(lambda err: recover_from_error(err))
```

## Testing Strategy

### Unit Tests (Pure Functions)

```python
def test_parse_front_matter():
    result = parse_yaml_front_matter("title: Test")
    assert result.is_right()
    assert result.get_or({})['title'] == "Test"
```

### Integration Tests (Pipelines)

```python
def test_complete_pipeline():
    content = "---\ntitle: Test\n---\n# Hello"
    result = parse_and_convert(content, "test.md")
    assert result.is_right()
    assert "Hello" in result.get_or(None).content
```

### Property-Based Tests

```python
@given(st.text())
def test_parse_is_inverse_of_render(text):
    # parse(render(x)) == x
    rendered = render(parse(text))
    assert rendered == text
```

## Conclusion

This architecture demonstrates that functional programming in Python:

- ✅ Works for real applications
- ✅ Improves code quality
- ✅ Enhances testability
- ✅ Enables safe concurrency
- ✅ Clarifies data flow
- ✅ Reduces bugs

All achieved with ~1800 lines of highly readable, composable code.
