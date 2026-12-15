"""Custom decorators for argument validation and call logging."""

from __future__ import annotations

from collections.abc import Callable
from functools import wraps
import inspect
import logging
from typing import Any, ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")

_LOGGER = logging.getLogger(__name__)


def _is_finite_number(value: Any) -> bool:
    """Return True if value is a real finite int or float (excluding bool)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    return value == value and value not in (float("inf"), float("-inf"))


def validate_positive(
    *arg_names: str,
    strictly_positive: bool = True,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Validate that specified numeric arguments are finite numbers above a threshold.

    Parameters
    ----------
    *arg_names : str
        Names of positional or keyword arguments to validate. If omitted, all
        numeric positional and keyword arguments passed to the wrapped callable
        are checked.
    strictly_positive : bool, optional
        If True (default), values must be strictly greater than ``0``.
        If False, values must be greater than or equal to ``0``.

    Returns
    -------
    Callable[[Callable[P, R]], Callable[P, R]]
        Decorator wrapping the target callable.

    Raises
    ------
    TypeError
        If a target argument is missing or not a valid number.
    ValueError
        If a target argument is non-finite or violates the positivity bound.

    Examples
    --------
    >>> @validate_positive("mass", strictly_positive=True)
    ... def scale_mass(mass: float, factor: float = 2.0) -> float:
    ...     return mass * factor
    >>> scale_mass(1.5)
    3.0
    >>> scale_mass(0.0)
    Traceback (most recent call last):
        ...
    ValueError: Argument 'mass' must be strictly positive (> 0), got 0.0.
    """
    target_names = set(arg_names)

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            bound = inspect.signature(func).bind(*args, **kwargs)
            bound.apply_defaults()

            names_to_check = target_names if target_names else set(bound.arguments.keys())
            for name in names_to_check:
                if name not in bound.arguments:
                    raise TypeError(f"Missing expected argument '{name}' for '{func.__name__}'.")
                val = bound.arguments[name]
                if not target_names and not isinstance(val, (int, float)):
                    continue
                if not _is_finite_number(val):
                    raise ValueError(f"Argument '{name}' must be a finite number, got {val!r}.")
                if strictly_positive and val <= 0:
                    raise ValueError(f"Argument '{name}' must be strictly positive (> 0), got {val!r}.")
                if not strictly_positive and val < 0:
                    raise ValueError(f"Argument '{name}' must be non-negative (>= 0), got {val!r}.")

            return func(*args, **kwargs)

        return wrapper

    return decorator


def log_call(level: int = logging.INFO) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Log function entry and completion at the specified logging level.

    Parameters
    ----------
    level : int, optional
        Logging level from Python's ``logging`` module (default is ``logging.INFO``).

    Returns
    -------
    Callable[[Callable[P, R]], Callable[P, R]]
        Decorator that logs calls to the wrapped callable.

    Examples
    --------
    >>> @log_call(level=logging.DEBUG)
    ... def add(a: int, b: int) -> int:
    ...     return a + b
    >>> add(2, 3)
    5
    """

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            _LOGGER.log(level, "Calling %s", func.__qualname__)
            result = func(*args, **kwargs)
            _LOGGER.log(level, "Completed %s", func.__qualname__)
            return result

        return wrapper

    return decorator