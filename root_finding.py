"""Root-finding algorithms used by the Tkinter calculator."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable


class MethodInputError(ValueError):
    """Raised when the selected numerical method receives invalid inputs."""


@dataclass
class IterationRecord:
    iteration: int
    estimate: float
    function_value: float
    error: float | None
    details: str = ""


@dataclass
class RootResult:
    method: str
    root: float
    iterations: int
    converged: bool
    message: str
    records: list[IterationRecord] = field(default_factory=list)


def _validate_common(tolerance: float, max_iterations: int) -> None:
    if tolerance <= 0:
        raise MethodInputError("Tolerance must be greater than zero.")
    if max_iterations <= 0:
        raise MethodInputError("Maximum iterations must be greater than zero.")


def _absolute_error(current: float, previous: float | None) -> float | None:
    if previous is None:
        return None
    return abs(current - previous)


def bisection_method(
    function: Callable[[float], float],
    left: float,
    right: float,
    tolerance: float,
    max_iterations: int,
) -> RootResult:
    _validate_common(tolerance, max_iterations)

    if left >= right:
        raise MethodInputError("For Bisection, the left bound must be less than the right bound.")

    f_left = function(left)
    f_right = function(right)
    if f_left * f_right > 0:
        raise MethodInputError("Bisection requires f(a) and f(b) to have opposite signs.")

    records: list[IterationRecord] = []
    previous_midpoint = None
    midpoint = left

    for iteration in range(1, max_iterations + 1):
        midpoint = (left + right) / 2.0
        f_mid = function(midpoint)
        error = _absolute_error(midpoint, previous_midpoint)
        details = f"[a, b] = [{left:.10g}, {right:.10g}]"
        records.append(IterationRecord(iteration, midpoint, f_mid, error, details))

        if abs(f_mid) <= tolerance or (error is not None and error <= tolerance):
            return RootResult(
                method="Bisection Method",
                root=midpoint,
                iterations=iteration,
                converged=True,
                message="Bisection converged successfully.",
                records=records,
            )

        if f_left * f_mid < 0:
            right = midpoint
            f_right = f_mid
        else:
            left = midpoint
            f_left = f_mid

        previous_midpoint = midpoint

    return RootResult(
        method="Bisection Method",
        root=midpoint,
        iterations=max_iterations,
        converged=False,
        message="Bisection reached the maximum number of iterations.",
        records=records,
    )


def false_position_method(
    function: Callable[[float], float],
    left: float,
    right: float,
    tolerance: float,
    max_iterations: int,
) -> RootResult:
    _validate_common(tolerance, max_iterations)

    if left >= right:
        raise MethodInputError(
            "For False Position, the left bound must be less than the right bound."
        )

    f_left = function(left)
    f_right = function(right)
    if f_left * f_right > 0:
        raise MethodInputError("False Position requires f(a) and f(b) to have opposite signs.")

    records: list[IterationRecord] = []
    previous_estimate = None
    estimate = left

    for iteration in range(1, max_iterations + 1):
        denominator = f_right - f_left
        if denominator == 0:
            raise MethodInputError("False Position failed because f(b) - f(a) became zero.")

        estimate = (left * f_right - right * f_left) / denominator
        f_estimate = function(estimate)
        error = _absolute_error(estimate, previous_estimate)
        details = f"[a, b] = [{left:.10g}, {right:.10g}]"
        records.append(IterationRecord(iteration, estimate, f_estimate, error, details))

        if abs(f_estimate) <= tolerance or (error is not None and error <= tolerance):
            return RootResult(
                method="False Position Method",
                root=estimate,
                iterations=iteration,
                converged=True,
                message="False Position converged successfully.",
                records=records,
            )

        if f_left * f_estimate < 0:
            right = estimate
            f_right = f_estimate
        else:
            left = estimate
            f_left = f_estimate

        previous_estimate = estimate

    return RootResult(
        method="False Position Method",
        root=estimate,
        iterations=max_iterations,
        converged=False,
        message="False Position reached the maximum number of iterations.",
        records=records,
    )


def newton_raphson_method(
    function: Callable[[float], float],
    initial_guess: float,
    tolerance: float,
    max_iterations: int,
) -> RootResult:
    _validate_common(tolerance, max_iterations)

    def derivative(x_value: float) -> float:
        step = max(1e-6, abs(x_value) * 1e-6)
        return (function(x_value + step) - function(x_value - step)) / (2 * step)

    records: list[IterationRecord] = []
    current = initial_guess

    for iteration in range(1, max_iterations + 1):
        f_current = function(current)
        derivative_value = derivative(current)
        if abs(derivative_value) < 1e-12:
            raise MethodInputError(
                "Newton-Raphson encountered a near-zero derivative. Try a different initial guess."
            )

        next_value = current - (f_current / derivative_value)
        f_next = function(next_value)
        error = abs(next_value - current)
        details = f"x_n = {current:.10g}, f'(x_n) = {derivative_value:.10g}"
        records.append(IterationRecord(iteration, next_value, f_next, error, details))

        if abs(f_next) <= tolerance or error <= tolerance:
            return RootResult(
                method="Newton-Raphson Method",
                root=next_value,
                iterations=iteration,
                converged=True,
                message="Newton-Raphson converged successfully.",
                records=records,
            )

        current = next_value

    return RootResult(
        method="Newton-Raphson Method",
        root=current,
        iterations=max_iterations,
        converged=False,
        message="Newton-Raphson reached the maximum number of iterations.",
        records=records,
    )


def secant_method(
    function: Callable[[float], float],
    first_guess: float,
    second_guess: float,
    tolerance: float,
    max_iterations: int,
) -> RootResult:
    _validate_common(tolerance, max_iterations)

    if first_guess == second_guess:
        raise MethodInputError("Secant method requires two different initial guesses.")

    records: list[IterationRecord] = []
    x_prev = first_guess
    x_curr = second_guess

    for iteration in range(1, max_iterations + 1):
        f_prev = function(x_prev)
        f_curr = function(x_curr)
        denominator = f_curr - f_prev
        if denominator == 0:
            raise MethodInputError("Secant method failed because f(x_n) - f(x_n-1) became zero.")

        x_next = x_curr - f_curr * (x_curr - x_prev) / denominator
        f_next = function(x_next)
        error = abs(x_next - x_curr)
        details = f"x_(n-1) = {x_prev:.10g}, x_n = {x_curr:.10g}"
        records.append(IterationRecord(iteration, x_next, f_next, error, details))

        if abs(f_next) <= tolerance or error <= tolerance:
            return RootResult(
                method="Secant Method",
                root=x_next,
                iterations=iteration,
                converged=True,
                message="Secant method converged successfully.",
                records=records,
            )

        x_prev, x_curr = x_curr, x_next

    return RootResult(
        method="Secant Method",
        root=x_curr,
        iterations=max_iterations,
        converged=False,
        message="Secant method reached the maximum number of iterations.",
        records=records,
    )
