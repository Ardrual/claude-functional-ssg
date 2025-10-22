---
title: Hello World - Functional Style
date: 2025-10-22
author: Functional Programmer
template: post
---

## Your First Functional Program

Welcome! This is a simple example of how functional programming makes code clearer and more maintainable.

### The Problem

Let's say we want to:

1. Take a list of numbers
2. Filter out negatives
3. Square each number
4. Sum the results

### The Imperative Way

```python
def process_numbers(numbers):
    result = 0
    for num in numbers:
        if num > 0:
            result += num * num
    return result
```

This works, but it's hard to understand what's happening at a glance.

### The Functional Way

```python
from functools import reduce

def process_numbers(numbers):
    return reduce(
        lambda acc, x: acc + x,
        map(lambda x: x * x,
            filter(lambda x: x > 0, numbers)),
        0
    )
```

Or even better with composition:

```python
from ssg.functional import pipe, fmap, ffilter, freduce

process_numbers = pipe(
    ffilter(lambda x: x > 0),
    fmap(lambda x: x * x),
    lambda nums: freduce(lambda a, b: a + b, nums, 0)
)
```

### Why Is This Better?

1. **Readable**: Each step is clear and separate
2. **Testable**: Each function can be tested independently
3. **Reusable**: Functions can be composed in different ways
4. **No side effects**: No hidden state changes

### Key Principles

**Pure Functions**: Same input → same output, always.

```python
# Pure
def add(a, b):
    return a + b

# Impure (modifies global state)
total = 0
def add_to_total(x):
    global total
    total += x
```

**Immutability**: Don't modify data, create new data.

```python
# Mutable (bad)
def add_item(items, item):
    items.append(item)
    return items

# Immutable (good)
def add_item(items, item):
    return (*items, item)
```

**Composition**: Build complex functions from simple ones.

```python
from ssg.functional import compose

add_one = lambda x: x + 1
double = lambda x: x * 2

add_one_then_double = compose(double, add_one)
result = add_one_then_double(5)  # (5 + 1) * 2 = 12
```

## Try It Yourself

This SSG is built entirely with these principles. Every transformation is:

- A pure function
- Working with immutable data
- Composable with other functions

Explore the code to see functional programming in action!
