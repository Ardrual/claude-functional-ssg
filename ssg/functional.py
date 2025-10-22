"""
Core functional programming utilities.

This module provides functional programming primitives that we'll use
throughout the SSG to maintain a functional style.
"""

from __future__ import annotations

from typing import TypeVar, Callable, Any, Iterable, Optional, Union
from functools import reduce, wraps
from itertools import chain

# Type variables for generic functions
A = TypeVar('A')
B = TypeVar('B')
C = TypeVar('C')


def compose(*functions: Callable) -> Callable:
    """
    Compose functions right to left.

    compose(f, g, h)(x) == f(g(h(x)))

    Example:
        >>> add_one = lambda x: x + 1
        >>> double = lambda x: x * 2
        >>> add_then_double = compose(double, add_one)
        >>> add_then_double(3)  # (3 + 1) * 2 = 8
        8
    """
    def composed(arg):
        return reduce(lambda acc, func: func(acc), reversed(functions), arg)
    return composed


def pipe(*functions: Callable) -> Callable:
    """
    Compose functions left to right (more intuitive for pipelines).

    pipe(f, g, h)(x) == h(g(f(x)))

    Example:
        >>> add_one = lambda x: x + 1
        >>> double = lambda x: x * 2
        >>> pipeline = pipe(add_one, double)
        >>> pipeline(3)  # (3 + 1) * 2 = 8
        8
    """
    def piped(arg):
        return reduce(lambda acc, func: func(acc), functions, arg)
    return piped


def curry(func: Callable) -> Callable:
    """
    Transform a function to allow partial application.

    Example:
        >>> @curry
        ... def add(a, b, c):
        ...     return a + b + c
        >>> add(1)(2)(3)
        6
        >>> add_one = add(1)
        >>> add_one(2, 3)
        6
    """
    @wraps(func)
    def curried(*args, **kwargs):
        if len(args) + len(kwargs) >= func.__code__.co_argcount:
            return func(*args, **kwargs)
        return lambda *more_args, **more_kwargs: curried(
            *(args + more_args), **{**kwargs, **more_kwargs}
        )
    return curried


def identity(x: A) -> A:
    """
    Identity function - returns its argument unchanged.
    Useful as a default or placeholder in functional compositions.
    """
    return x


def const(value: A) -> Callable[..., A]:
    """
    Return a function that always returns the given value.

    Example:
        >>> always_five = const(5)
        >>> always_five(1, 2, 3)
        5
    """
    return lambda *args, **kwargs: value


@curry
def fmap(func: Callable[[A], B], iterable: Iterable[A]) -> map:
    """
    Curried map function (lazy evaluation via generator).

    Example:
        >>> double = lambda x: x * 2
        >>> list(fmap(double, [1, 2, 3]))
        [2, 4, 6]
        >>> double_all = fmap(double)
        >>> list(double_all([1, 2, 3]))
        [2, 4, 6]
    """
    return map(func, iterable)


@curry
def ffilter(predicate: Callable[[A], bool], iterable: Iterable[A]) -> filter:
    """
    Curried filter function (lazy evaluation via generator).

    Example:
        >>> is_even = lambda x: x % 2 == 0
        >>> list(ffilter(is_even, [1, 2, 3, 4]))
        [2, 4]
    """
    return filter(predicate, iterable)


@curry
def freduce(func: Callable[[A, B], A], iterable: Iterable[B], initial: A = None) -> A:
    """
    Curried reduce function.

    Example:
        >>> add = lambda a, b: a + b
        >>> freduce(add, [1, 2, 3, 4], 0)
        10
    """
    if initial is None:
        return reduce(func, iterable)
    return reduce(func, iterable, initial)


def flatten(iterable: Iterable[Iterable[A]]) -> chain:
    """
    Flatten one level of nesting.

    Example:
        >>> list(flatten([[1, 2], [3, 4], [5]]))
        [1, 2, 3, 4, 5]
    """
    return chain.from_iterable(iterable)


@curry
def apply(func: Callable, arg: A) -> B:
    """
    Apply a function to an argument. Useful for point-free style.

    Example:
        >>> apply(len, "hello")
        5
    """
    return func(arg)


# Maybe monad for handling optional values functionally
class Maybe:
    """
    Maybe monad for handling optional values without None checks.
    Represents a value that might not exist.
    """

    def __init__(self, value: Optional[A]):
        self._value = value

    @staticmethod
    def of(value: A) -> 'Maybe[A]':
        """Create a Maybe from a value."""
        return Maybe(value)

    @staticmethod
    def nothing() -> 'Maybe':
        """Create a Maybe representing no value."""
        return Maybe(None)

    def is_just(self) -> bool:
        """Check if Maybe contains a value."""
        return self._value is not None

    def is_nothing(self) -> bool:
        """Check if Maybe is empty."""
        return self._value is None

    def map(self, func: Callable[[A], B]) -> 'Maybe[B]':
        """
        Apply a function to the value if it exists.

        Example:
            >>> Maybe.of(5).map(lambda x: x * 2).get_or(0)
            10
            >>> Maybe.nothing().map(lambda x: x * 2).get_or(0)
            0
        """
        if self.is_nothing():
            return Maybe.nothing()
        return Maybe.of(func(self._value))

    def flat_map(self, func: Callable[[A], 'Maybe[B]']) -> 'Maybe[B]':
        """
        Apply a function that returns a Maybe, avoiding nested Maybes.
        """
        if self.is_nothing():
            return Maybe.nothing()
        return func(self._value)

    def filter(self, predicate: Callable[[A], bool]) -> 'Maybe[A]':
        """
        Filter the Maybe based on a predicate.
        """
        if self.is_nothing() or not predicate(self._value):
            return Maybe.nothing()
        return self

    def get_or(self, default: B) -> Union[A, B]:
        """
        Get the value or return a default.

        Example:
            >>> Maybe.of(5).get_or(0)
            5
            >>> Maybe.nothing().get_or(0)
            0
        """
        return self._value if self.is_just() else default

    def get_or_else(self, func: Callable[[], B]) -> Union[A, B]:
        """
        Get the value or compute a default lazily.
        """
        return self._value if self.is_just() else func()

    def __repr__(self) -> str:
        if self.is_just():
            return f"Just({self._value})"
        return "Nothing"


# Either monad for error handling without exceptions
class Either:
    """
    Either monad for error handling.
    Represents a value that can be either a success (Right) or failure (Left).
    """

    def __init__(self, value: Any, is_right: bool = True):
        self._value = value
        self._is_right = is_right

    @staticmethod
    def right(value: A) -> 'Either[None, A]':
        """Create a Right (success) value."""
        return Either(value, is_right=True)

    @staticmethod
    def left(value: A) -> 'Either[A, None]':
        """Create a Left (error) value."""
        return Either(value, is_right=False)

    def is_right(self) -> bool:
        """Check if this is a Right (success)."""
        return self._is_right

    def is_left(self) -> bool:
        """Check if this is a Left (error)."""
        return not self._is_right

    def map(self, func: Callable[[A], B]) -> 'Either':
        """Apply function to Right value, leave Left unchanged."""
        if self.is_left():
            return self
        return Either.right(func(self._value))

    def flat_map(self, func: Callable[[A], 'Either[B]']) -> 'Either':
        """Apply function that returns Either, avoiding nested Eithers."""
        if self.is_left():
            return self
        return func(self._value)

    def map_left(self, func: Callable[[A], B]) -> 'Either':
        """Apply function to Left value, leave Right unchanged."""
        if self.is_right():
            return self
        return Either.left(func(self._value))

    def get_or(self, default: B) -> Union[A, B]:
        """Get Right value or return default."""
        return self._value if self.is_right() else default

    def get_or_else(self, func: Callable[[A], B]) -> Union[A, B]:
        """Get Right value or compute from Left value."""
        return self._value if self.is_right() else func(self._value)

    def __repr__(self) -> str:
        if self.is_right():
            return f"Right({self._value})"
        return f"Left({self._value})"


# Utility to convert exception-throwing code to Either
def try_either(func: Callable[[], A]) -> Either:
    """
    Execute a function and wrap result in Either.
    Catches exceptions and returns them as Left values.

    Example:
        >>> try_either(lambda: 1 / 0).is_left()
        True
        >>> try_either(lambda: 1 + 1).get_or(0)
        2
    """
    try:
        return Either.right(func())
    except Exception as e:
        return Either.left(str(e))
