# Root Finding Calculator App

A GUI-based Python application for solving nonlinear equations with classic numerical methods. The project uses `Tkinter` for the desktop interface and includes optional plotting with `matplotlib`.

## Features

- Enter an equation in terms of `x`
- Solve with:
  - Bisection Method
  - False Position (Regula Falsi)
  - Newton-Raphson Method
  - Secant Method
- Configure:
  - Initial guesses or interval
  - Tolerance
  - Maximum iterations
- View:
  - Root approximation
  - Iteration count
  - Error at each step
  - Step-by-step iteration table
- Compare all methods in one click
- Export results to `.txt` or `.csv`
- Plot the function when `matplotlib` is installed

## Project Files

- `app.py` - Tkinter GUI and user interaction
- `expression_utils.py` - safe expression parsing and evaluation
- `root_finding.py` - numerical method implementations

## How Each Method Works

### 1. Bisection Method

This method starts with an interval `[a, b]` where the function changes sign. It repeatedly cuts the interval in half and keeps the sub-interval that still contains the root.

- Strength: very reliable
- Limitation: can be slower than open methods

### 2. False Position Method

This method also starts with an interval `[a, b]` where the sign changes, but instead of using the midpoint, it uses the x-intercept of the secant line through `(a, f(a))` and `(b, f(b))`.

- Strength: often faster than Bisection
- Limitation: may slow down for some functions

### 3. Newton-Raphson Method

This method begins with one initial guess `x0` and updates it using the derivative:

`x_(n+1) = x_n - f(x_n) / f'(x_n)`

This project estimates the derivative numerically.

- Strength: usually very fast near the root
- Limitation: sensitive to the starting guess and derivative behavior

### 4. Secant Method

This method uses two initial guesses and avoids direct derivative calculation. It approximates the derivative using a secant line.

- Strength: faster than many bracketing methods
- Limitation: can fail if the guesses are poor

## Running the Project

1. Make sure Python 3 is installed.
2. Open the project folder in your Python IDE or terminal.
3. Run:

```bash
python app.py
```

## Optional Plot Support

To enable graph plotting, install `matplotlib`:

```bash
pip install matplotlib
```

If `matplotlib` is not installed, the calculator still works and simply disables plotting.

## Input Guidelines

- Use `x` as the variable
- You may use operators like `+`, `-`, `*`, `/`, `^`
- Supported functions include:
  - `sin(x)`
  - `cos(x)`
  - `tan(x)`
  - `exp(x)`
  - `log(x)`
  - `sqrt(x)`
  - `abs(x)`
- Supported constants:
  - `pi`
  - `e`

## Sample Test Cases

### Case 1

- Equation: `x^3 - x - 2`
- Interval / guesses: `1` and `2`
- Expected root: about `1.52138`

### Case 2

- Equation: `cos(x) - x`
- Interval / guesses: `0` and `1`
- Expected root: about `0.73909`

### Case 3

- Equation: `x^2 - 4`
- Interval / guesses: `0` and `3`
- Expected root: `2`

### Case 4

- Equation: `exp(-x) - x`
- Interval / guesses: `0` and `1`
- Expected root: about `0.56714`

## Notes on Error Handling

The app validates:

- missing or invalid equations
- invalid numeric inputs
- intervals that do not bracket a root for bracketing methods
- zero or near-zero denominator situations
- Newton-Raphson derivative problems

## Suggested Demo Flow

1. Start with `x^3 - x - 2`
2. Enter `1` and `2` as the guesses
3. Keep tolerance at `0.0001`
4. Keep max iterations at `50`
5. Click each method button to compare their convergence
6. Use `Compare All` for a quick overview
7. Use `Plot Function` to visualize the graph

## Summary

This project is a complete desktop application for a Numerical Methods mini-project. It combines algorithm implementation, GUI design, validation, and optional visualization in a single Python project.
