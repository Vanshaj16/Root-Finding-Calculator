"""Utilities for safely parsing and evaluating mathematical expressions."""

from __future__ import annotations

import ast
import math
from typing import Callable


ALLOWED_FUNCTIONS = {
    "abs": abs,
    "acos": math.acos,
    "acosh": math.acosh,
    "asin": math.asin,
    "asinh": math.asinh,
    "atan": math.atan,
    "atanh": math.atanh,
    "ceil": math.ceil,
    "cos": math.cos,
    "cosh": math.cosh,
    "exp": math.exp,
    "fabs": math.fabs,
    "floor": math.floor,
    "log": math.log,
    "log10": math.log10,
    "sin": math.sin,
    "sinh": math.sinh,
    "sqrt": math.sqrt,
    "tan": math.tan,
    "tanh": math.tanh,
}

ALLOWED_CONSTANTS = {
    "e": math.e,
    "pi": math.pi,
}

ALLOWED_NAMES = set(ALLOWED_FUNCTIONS) | set(ALLOWED_CONSTANTS) | {"x"}

ALLOWED_NODE_TYPES = (
    ast.Expression,
    ast.BinOp,
    ast.UnaryOp,
    ast.Call,
    ast.Name,
    ast.Load,
    ast.Constant,
    ast.Add,
    ast.Sub,
    ast.Mult,
    ast.Div,
    ast.Pow,
    ast.Mod,
    ast.FloorDiv,
    ast.USub,
    ast.UAdd,
)


class ExpressionError(ValueError):
    """Raised when the user enters an invalid mathematical expression."""


def normalize_expression(expression: str) -> str:
    """Convert user-friendly syntax into Python-compatible syntax."""
    return expression.strip().replace("^", "**")


def _validate_ast(node: ast.AST) -> None:
    for child in ast.walk(node):
        if not isinstance(child, ALLOWED_NODE_TYPES):
            raise ExpressionError(
                f"Unsupported expression element: {type(child).__name__}"
            )

        if isinstance(child, ast.Name) and child.id not in ALLOWED_NAMES:
            raise ExpressionError(
                f"Unknown symbol '{child.id}'. Use only x and supported math functions."
            )

        if isinstance(child, ast.Call):
            if not isinstance(child.func, ast.Name):
                raise ExpressionError("Only direct math function calls are allowed.")
            if child.func.id not in ALLOWED_FUNCTIONS:
                raise ExpressionError(
                    f"Function '{child.func.id}' is not supported in this calculator."
                )


def compile_expression(expression: str) -> tuple[object, str]:
    """Validate and compile a mathematical expression for repeated evaluation."""
    normalized = normalize_expression(expression)

    if not normalized:
        raise ExpressionError("Please enter an equation in terms of x.")

    try:
        parsed = ast.parse(normalized, mode="eval")
    except SyntaxError as exc:
        raise ExpressionError(f"Invalid expression syntax: {exc.msg}") from exc

    _validate_ast(parsed)
    compiled = compile(parsed, "<expression>", "eval")
    return compiled, normalized


def build_function(expression: str) -> tuple[Callable[[float], float], str]:
    """Return a callable f(x) built from the validated expression."""
    compiled, normalized = compile_expression(expression)
    globals_dict = {"__builtins__": {}}
    locals_template = {**ALLOWED_FUNCTIONS, **ALLOWED_CONSTANTS}

    def function(x: float) -> float:
        locals_dict = dict(locals_template)
        locals_dict["x"] = x
        try:
            value = eval(compiled, globals_dict, locals_dict)
        except ZeroDivisionError as exc:
            raise ExpressionError("Division by zero occurred while evaluating f(x).") from exc
        except ValueError as exc:
            raise ExpressionError(str(exc)) from exc
        except OverflowError as exc:
            raise ExpressionError("The expression overflowed for the chosen x value.") from exc
        except Exception as exc:  # pragma: no cover - defensive fallback
            raise ExpressionError(f"Could not evaluate the expression: {exc}") from exc

        if isinstance(value, complex):
            raise ExpressionError("Complex values are not supported for this calculator.")

        return float(value)

    return function, normalized
