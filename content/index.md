---
title: Welcome to Functional SSG
date: 2025-10-22
template: base
---

## What is This?

Welcome to the **Functional Static Site Generator** - a demonstration project showing how to build a practical application using functional programming principles in Python.

## Key Features

This SSG demonstrates several important functional programming concepts:

- **Pure Functions**: All transformations are pure functions that always return the same output for the same input
- **Immutability**: Data structures like `Document`, `FileInfo`, and `Template` are immutable
- **Function Composition**: Complex operations are built by composing simple functions
- **Monads**: `Maybe` and `Either` monads handle optional values and errors without exceptions
- **Higher-Order Functions**: Functions that take or return other functions
- **Lazy Evaluation**: Using generators for efficient processing

## How It Works

The SSG processes your content through a functional pipeline:

1. **Discover** content files (Markdown with YAML front matter)
2. **Parse** each file into an immutable `Document`
3. **Transform** markdown to HTML
4. **Render** using templates
5. **Write** output files

Each step is a pure function, making the system:

- Predictable and testable
- Easy to understand and modify
- Composable and extensible
- Safe for concurrent processing

## Learn More

Check out these posts to dive deeper:

- [Understanding Functional Programming](/posts/functional-programming.html) - A comprehensive guide
- [Hello World in Functional Style](/posts/hello-world.html) - A simple example

## The Code

This entire SSG is built with:

- **No classes** with mutable state
- **No global variables**
- **No side effects** (except I/O, which is isolated)
- **Type hints** throughout for clarity

Browse the source code to see functional programming in action!
