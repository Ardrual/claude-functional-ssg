# Quick Start Guide

Get up and running with the Functional SSG in 5 minutes!

## Installation

```bash
# Clone or navigate to the repository
cd claude-functional-ssg

# Install dependencies
pip install markdown pyyaml

# Build the example site
python build.py
```

## Project Structure

```
claude-functional-ssg/
├── ssg/                      # SSG source code
│   ├── functional.py         # Functional utilities (compose, pipe, curry, Maybe, Either)
│   ├── parser.py             # Markdown & front matter parsing
│   ├── template.py           # Template rendering
│   ├── files.py              # File I/O operations
│   └── pipeline.py           # Main build pipeline
├── content/                  # Your content (Markdown)
│   ├── index.md
│   └── posts/
│       ├── hello-world.md
│       └── functional-programming.md
├── templates/                # HTML templates
│   ├── base.html
│   └── post.html
├── static/                   # Static assets (CSS, images)
│   └── style.css
├── output/                   # Generated site (after build)
└── build.py                  # CLI entry point
```

## Create Your First Post

1. Create a new file in `content/posts/`:

```bash
touch content/posts/my-first-post.md
```

2. Add front matter and content:

```markdown
---
title: My First Post
date: 2025-10-22
author: Your Name
template: post
---

## Hello World!

This is my first post using the **Functional SSG**.

### What I learned:

- Pure functions are predictable
- Immutability prevents bugs
- Function composition is powerful
```

3. Build and view:

```bash
python build.py
cd output
python -m http.server 8000
```

Visit http://localhost:8000/posts/my-first-post.html

## Front Matter Options

Available in the YAML front matter of any `.md` file:

```yaml
---
title: Page Title              # Required: Page title
date: 2025-10-22              # Optional: Publication date
author: Author Name            # Optional: Author
template: base                 # Optional: Template to use (default: base)
# Any custom fields you want!
custom_field: value
---
```

All front matter fields become available in templates as `{{ field_name }}`.

## Templates

Templates use simple `{{ variable }}` syntax:

```html
<!DOCTYPE html>
<html>
<head>
    <title>{{ title }}</title>
</head>
<body>
    <h1>{{ title }}</h1>
    <time>{{ date }}</time>
    <div>{{ content }}</div>
</body>
</html>
```

Available variables:
- `{{ content }}` - Rendered HTML content
- `{{ title }}` - From front matter
- `{{ date }}` - From front matter
- `{{ word_count }}` - Auto-calculated
- `{{ author }}` - From front matter
- Any custom front matter fields

## Functional Programming Highlights

### Pure Functions Example

```python
from ssg.functional import pipe

# Build a processing pipeline
process = pipe(
    lambda x: x.strip(),
    lambda x: x.lower(),
    lambda x: x.replace(' ', '-')
)

slug = process("Hello World")  # "hello-world"
```

### Maybe Monad Example

```python
from ssg.functional import Maybe

# Handle optional values without None checks
result = Maybe.of(user_input)\
    .map(lambda x: x.strip())\
    .map(lambda x: x.upper())\
    .filter(lambda x: len(x) > 0)\
    .get_or("DEFAULT")
```

### Either Monad Example

```python
from ssg import read_file

# Chain operations that might fail
result = read_file("content.md")\
    .map(parse_markdown)\
    .map(render_html)\
    .get_or_else(lambda err: f"Error: {err}")
```

### Function Composition

```python
from ssg.functional import compose

add_one = lambda x: x + 1
double = lambda x: x * 2

# Compose right to left
transform = compose(double, add_one)
transform(5)  # (5 + 1) * 2 = 12
```

### Currying

```python
from ssg.functional import curry

@curry
def greet(greeting, name):
    return f"{greeting}, {name}!"

say_hello = greet("Hello")
say_hello("Alice")  # "Hello, Alice!"
say_hello("Bob")    # "Hello, Bob!"
```

## Common Tasks

### Rebuild the site

```bash
python build.py
```

### Clean output directory

```bash
rm -rf output
python build.py
```

### Add a new template

1. Create `templates/custom.html`
2. Use in front matter: `template: custom`

### Add static assets

Place files in `static/`:
- `static/images/photo.jpg`
- `static/js/script.js`
- `static/css/extra.css`

Reference in templates: `/static/images/photo.jpg`

### Customize the build

Edit `build.py` to customize the build process:

```python
from pathlib import Path
from ssg import SiteConfig, build_site

# Custom configuration
config = SiteConfig(
    content_dir=Path("my-content"),
    template_dir=Path("my-templates"),
    static_dir=Path("my-static"),
    output_dir=Path("dist"),
    default_template="page"
)

build_site(config)
```

## Learn More

- **README.md** - Overview and concepts
- **TUTORIAL.md** - In-depth walkthrough
- **ssg/** - Browse the source code

## Key Functional Concepts

1. **Pure Functions** - Same input → same output, no side effects
2. **Immutability** - Data never changes, create new data instead
3. **Function Composition** - Build complex from simple functions
4. **Higher-Order Functions** - Functions that take/return functions
5. **Monads** - Handle optionals and errors functionally

## Tips

- Keep functions pure for easy testing
- Use immutable data structures
- Compose small functions into pipelines
- Handle errors with Either monad
- Leverage currying for reusable transformations

Happy functional programming! 🎉
