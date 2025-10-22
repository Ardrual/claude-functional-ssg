# Functional Static Site Generator (SSG) in Python

A static site generator built with functional programming paradigms in Python to demonstrate how functional concepts work in practice.

## What is a Static Site Generator?

A Static Site Generator (SSG) converts content files (like Markdown) into static HTML files that can be served by any web server. The process typically involves:

1. Reading content files (Markdown with front matter)
2. Parsing and transforming content
3. Applying templates
4. Writing output HTML files
5. Copying static assets

## Functional Programming Concepts Used

This project demonstrates key functional programming paradigms in Python:

### 1. **Pure Functions**
Functions that:
- Always return the same output for the same input
- Have no side effects (don't modify external state)
- Don't depend on external mutable state

```python
# Pure function
def add(a, b):
    return a + b
```

### 2. **Immutability**
Data structures that cannot be modified after creation. We use:
- Tuples instead of lists where possible
- Frozen dataclasses
- Creating new objects instead of modifying existing ones

### 3. **Function Composition**
Combining simple functions to create more complex operations:

```python
compose(f, g, h)(x) == f(g(h(x)))
```

### 4. **Higher-Order Functions**
Functions that:
- Take other functions as arguments
- Return functions as results
- Examples: `map()`, `filter()`, `reduce()`

### 5. **Lazy Evaluation**
Using generators and iterators to compute values only when needed:

```python
# Generator expression (lazy)
(x * 2 for x in range(1000000))
```

### 6. **Function Currying**
Transforming a function that takes multiple arguments into a sequence of functions:

```python
curry(add)(1)(2) == add(1, 2)
```

### 7. **Declarative Style**
Expressing what you want rather than how to do it:

```python
# Declarative
filtered = filter(lambda x: x > 0, numbers)

# vs Imperative
filtered = []
for x in numbers:
    if x > 0:
        filtered.append(x)
```

## Project Structure

```
.
├── ssg/
│   ├── __init__.py
│   ├── functional.py      # Core functional utilities
│   ├── parser.py          # Markdown & front matter parsing
│   ├── template.py        # Template rendering
│   ├── files.py           # File I/O operations
│   └── pipeline.py        # SSG pipeline composition
├── content/               # Example content
│   ├── index.md
│   └── posts/
│       └── hello.md
├── templates/            # HTML templates
│   ├── base.html
│   └── post.html
├── static/              # Static assets
│   └── style.css
├── output/              # Generated site
├── build.py            # CLI entry point
└── README.md
```

## Installation

```bash
# Create virtual environment (optional)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
# Build the site
python build.py

# The generated site will be in the output/ directory
```

## Key Features

- **Markdown Support**: Parse Markdown with YAML front matter
- **Template System**: Simple but powerful templating
- **Pure Functional Pipeline**: All transformations use pure functions
- **Composable**: Easy to extend with new transformations
- **Type Hints**: Full type annotations for clarity

## Learning Resources

- **Functional Programming in Python**: The `functools` and `itertools` modules
- **Immutability**: Using `dataclasses(frozen=True)` and tuples
- **Function Composition**: Building complex operations from simple functions
- **Monadic Patterns**: Optional/Maybe pattern for error handling

## How It Works

The SSG uses a functional pipeline:

```
Content Files → Parse → Transform → Template → Write → HTML Files
```

Each step is a pure function that transforms immutable data structures, making the system:
- **Predictable**: Same input always produces same output
- **Testable**: Easy to test each function in isolation
- **Composable**: Functions can be combined in different ways
- **Parallelizable**: Pure functions can run concurrently safely
