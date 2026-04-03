"""Tkinter GUI application for nonlinear root finding."""

from __future__ import annotations

import csv
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText

from expression_utils import ExpressionError, build_function
from root_finding import (
    MethodInputError,
    RootResult,
    bisection_method,
    false_position_method,
    newton_raphson_method,
    secant_method,
)

try:
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure

    MATPLOTLIB_AVAILABLE = True
except Exception:  # pragma: no cover - optional dependency
    MATPLOTLIB_AVAILABLE = False


class RootFindingApp:
    """Desktop calculator that applies several numerical root-finding methods."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Root Finding Calculator App")
        self.root.geometry("1200x760")
        self.root.minsize(1020, 680)

        self.last_result: RootResult | None = None
        self.last_comparison: list[RootResult] = []

        self._configure_style()
        self._build_layout()

    def _configure_style(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#f5f7fb")
        style.configure("TLabelframe", background="#f5f7fb")
        style.configure("TLabelframe.Label", background="#f5f7fb", font=("Segoe UI", 10, "bold"))
        style.configure("TLabel", background="#f5f7fb", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 16, "bold"), foreground="#17324d")
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"))

    def _build_layout(self) -> None:
        container = ttk.Frame(self.root, padding=16)
        container.pack(fill="both", expand=True)
        container.columnconfigure(0, weight=2)
        container.columnconfigure(1, weight=3)
        container.rowconfigure(1, weight=1)

        header = ttk.Label(container, text="Root Finding Calculator App", style="Header.TLabel")
        header.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))

        left_panel = ttk.Frame(container)
        left_panel.grid(row=1, column=0, sticky="nsew", padx=(0, 12))
        left_panel.columnconfigure(0, weight=1)

        right_panel = ttk.Frame(container)
        right_panel.grid(row=1, column=1, sticky="nsew")
        right_panel.columnconfigure(0, weight=1)
        right_panel.rowconfigure(1, weight=1)
        right_panel.rowconfigure(2, weight=1)

        self._build_inputs(left_panel)
        self._build_actions(left_panel)
        self._build_summary(right_panel)
        self._build_iteration_table(right_panel)
        self._build_log(right_panel)

    def _build_inputs(self, parent: ttk.Frame) -> None:
        frame = ttk.LabelFrame(parent, text="Inputs", padding=12)
        frame.grid(row=0, column=0, sticky="new")
        frame.columnconfigure(1, weight=1)

        ttk.Label(frame, text="Equation f(x)").grid(row=0, column=0, sticky="w", pady=4)
        self.equation_var = tk.StringVar(value="x^3 - x - 2")
        ttk.Entry(frame, textvariable=self.equation_var).grid(
            row=0, column=1, columnspan=3, sticky="ew", pady=4
        )

        ttk.Label(frame, text="Left bound / x0").grid(row=1, column=0, sticky="w", pady=4)
        self.left_var = tk.StringVar(value="1")
        ttk.Entry(frame, textvariable=self.left_var, width=12).grid(row=1, column=1, sticky="ew", pady=4)

        ttk.Label(frame, text="Right bound / x1").grid(row=1, column=2, sticky="w", padx=(10, 0), pady=4)
        self.right_var = tk.StringVar(value="2")
        ttk.Entry(frame, textvariable=self.right_var, width=12).grid(row=1, column=3, sticky="ew", pady=4)

        ttk.Label(frame, text="Tolerance").grid(row=2, column=0, sticky="w", pady=4)
        self.tolerance_var = tk.StringVar(value="0.0001")
        ttk.Entry(frame, textvariable=self.tolerance_var).grid(row=2, column=1, sticky="ew", pady=4)

        ttk.Label(frame, text="Max iterations").grid(row=2, column=2, sticky="w", padx=(10, 0), pady=4)
        self.max_iter_var = tk.StringVar(value="50")
        ttk.Entry(frame, textvariable=self.max_iter_var).grid(row=2, column=3, sticky="ew", pady=4)

        hint = (
            "Use x as the variable. Supported functions include sin, cos, tan, exp, log, sqrt, "
            "abs, and constants pi, e."
        )
        ttk.Label(frame, text=hint, wraplength=390, foreground="#4c6176").grid(
            row=3, column=0, columnspan=4, sticky="w", pady=(8, 2)
        )

    def _build_actions(self, parent: ttk.Frame) -> None:
        frame = ttk.LabelFrame(parent, text="Methods", padding=12)
        frame.grid(row=1, column=0, sticky="new", pady=(12, 0))
        frame.columnconfigure(0, weight=1)
        frame.columnconfigure(1, weight=1)

        buttons = [
            ("Bisection", self.run_bisection),
            ("False Position", self.run_false_position),
            ("Newton-Raphson", self.run_newton),
            ("Secant", self.run_secant),
            ("Compare All", self.compare_methods),
            ("Plot Function", self.plot_function),
            ("Export Results", self.export_results),
            ("Clear Output", self.clear_output),
        ]

        for index, (label, command) in enumerate(buttons):
            row, column = divmod(index, 2)
            style = "Accent.TButton" if label in {"Compare All", "Plot Function"} else "TButton"
            ttk.Button(frame, text=label, command=command, style=style).grid(
                row=row,
                column=column,
                sticky="ew",
                padx=4,
                pady=4,
            )

        if not MATPLOTLIB_AVAILABLE:
            ttk.Label(
                frame,
                text="Matplotlib is not available, so plotting is disabled.",
                foreground="#8a4d0f",
                wraplength=360,
            ).grid(row=4, column=0, columnspan=2, sticky="w", pady=(8, 0))

    def _build_summary(self, parent: ttk.Frame) -> None:
        frame = ttk.LabelFrame(parent, text="Result Summary", padding=12)
        frame.grid(row=0, column=0, sticky="ew")
        frame.columnconfigure(1, weight=1)

        self.method_var = tk.StringVar(value="Method: -")
        self.root_var = tk.StringVar(value="Root: -")
        self.iterations_var = tk.StringVar(value="Iterations: -")
        self.status_var = tk.StringVar(value="Status: Waiting for input")

        summary_vars = [
            self.method_var,
            self.root_var,
            self.iterations_var,
            self.status_var,
        ]
        for index, variable in enumerate(summary_vars):
            ttk.Label(frame, textvariable=variable, font=("Segoe UI", 10, "bold" if index == 0 else "normal")).grid(
                row=index,
                column=0,
                sticky="w",
                pady=2,
            )

    def _build_iteration_table(self, parent: ttk.Frame) -> None:
        frame = ttk.LabelFrame(parent, text="Iteration Details", padding=8)
        frame.grid(row=1, column=0, sticky="nsew", pady=(12, 12))
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        columns = ("iteration", "estimate", "fx", "error", "details")
        self.table = ttk.Treeview(frame, columns=columns, show="headings", height=14)
        headings = {
            "iteration": "Iteration",
            "estimate": "Estimate",
            "fx": "f(x)",
            "error": "Error",
            "details": "Step Details",
        }
        widths = {
            "iteration": 90,
            "estimate": 130,
            "fx": 130,
            "error": 110,
            "details": 330,
        }

        for column in columns:
            self.table.heading(column, text=headings[column])
            self.table.column(column, width=widths[column], anchor="center")

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")

    def _build_log(self, parent: ttk.Frame) -> None:
        frame = ttk.LabelFrame(parent, text="Process Output", padding=8)
        frame.grid(row=2, column=0, sticky="nsew")
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)

        self.log_text = ScrolledText(frame, wrap="word", font=("Consolas", 10), height=10)
        self.log_text.grid(row=0, column=0, sticky="nsew")
        self.log_text.insert(
            "end",
            "Enter an equation, choose a method, and the calculator will display the step-by-step process.\n",
        )
        self.log_text.configure(state="disabled")

    def _parse_float(self, raw_value: str, label: str) -> float:
        try:
            return float(raw_value)
        except ValueError as exc:
            raise MethodInputError(f"{label} must be a valid number.") from exc

    def _parse_int(self, raw_value: str, label: str) -> int:
        try:
            return int(raw_value)
        except ValueError as exc:
            raise MethodInputError(f"{label} must be an integer.") from exc

    def _collect_common_inputs(self) -> tuple:
        function, normalized = build_function(self.equation_var.get())
        left = self._parse_float(self.left_var.get(), "Left bound / x0")
        right = self._parse_float(self.right_var.get(), "Right bound / x1")
        tolerance = self._parse_float(self.tolerance_var.get(), "Tolerance")
        max_iterations = self._parse_int(self.max_iter_var.get(), "Max iterations")
        return function, normalized, left, right, tolerance, max_iterations

    def _run_method(self, runner) -> None:
        try:
            function, normalized, left, right, tolerance, max_iterations = self._collect_common_inputs()
            result = runner(function, left, right, tolerance, max_iterations)
        except (ExpressionError, MethodInputError, ValueError) as exc:
            self._show_error(str(exc))
            return

        self.last_result = result
        self.last_comparison = []
        self._display_result(result, normalized)

    def run_bisection(self) -> None:
        self._run_method(
            lambda function, left, right, tolerance, max_iterations: bisection_method(
                function, left, right, tolerance, max_iterations
            )
        )

    def run_false_position(self) -> None:
        self._run_method(
            lambda function, left, right, tolerance, max_iterations: false_position_method(
                function, left, right, tolerance, max_iterations
            )
        )

    def run_newton(self) -> None:
        self._run_method(
            lambda function, left, _right, tolerance, max_iterations: newton_raphson_method(
                function, left, tolerance, max_iterations
            )
        )

    def run_secant(self) -> None:
        self._run_method(
            lambda function, left, right, tolerance, max_iterations: secant_method(
                function, left, right, tolerance, max_iterations
            )
        )

    def compare_methods(self) -> None:
        try:
            function, normalized, left, right, tolerance, max_iterations = self._collect_common_inputs()
        except (ExpressionError, MethodInputError, ValueError) as exc:
            self._show_error(str(exc))
            return

        method_specs = [
            ("Bisection Method", lambda: bisection_method(function, left, right, tolerance, max_iterations)),
            ("False Position Method", lambda: false_position_method(function, left, right, tolerance, max_iterations)),
            ("Newton-Raphson Method", lambda: newton_raphson_method(function, left, tolerance, max_iterations)),
            ("Secant Method", lambda: secant_method(function, left, right, tolerance, max_iterations)),
        ]

        results: list[RootResult] = []
        notes: list[str] = [f"Comparison for f(x) = {normalized}"]

        for name, execute in method_specs:
            try:
                result = execute()
                results.append(result)
                notes.append(
                    f"{result.method}: root={result.root:.10f}, iterations={result.iterations}, "
                    f"converged={'Yes' if result.converged else 'No'}"
                )
            except (ExpressionError, MethodInputError, ValueError) as exc:
                notes.append(f"{name}: failed - {exc}")

        self.last_comparison = results
        if results:
            converged_results = [item for item in results if item.converged]
            fastest_pool = converged_results or results
            fastest = min(fastest_pool, key=lambda item: item.iterations)
            self.last_result = fastest
            self._display_result(fastest, normalized)
            notes.append(f"Fastest method in this run: {fastest.method}")
        else:
            self.last_result = None
            self.clear_output()

        self._write_log("\n".join(notes))

    def plot_function(self) -> None:
        if not MATPLOTLIB_AVAILABLE:
            self._show_error("Matplotlib is not installed, so graph plotting is unavailable.")
            return

        try:
            function, normalized, left, right, _tolerance, _max_iterations = self._collect_common_inputs()
        except (ExpressionError, MethodInputError, ValueError) as exc:
            self._show_error(str(exc))
            return

        span = max(abs(right - left), 1.0)
        x_min = left - span
        x_max = right + span
        x_values = [x_min + (x_max - x_min) * i / 199 for i in range(200)]
        y_values = []

        for x_value in x_values:
            try:
                y_values.append(function(x_value))
            except Exception:
                y_values.append(float("nan"))

        plot_window = tk.Toplevel(self.root)
        plot_window.title("Function Plot")
        plot_window.geometry("760x520")

        figure = Figure(figsize=(7, 4.6), dpi=100)
        axis = figure.add_subplot(111)
        axis.plot(x_values, y_values, color="#135d8f", linewidth=2, label=f"f(x) = {normalized}")
        axis.axhline(0, color="#444444", linewidth=1)
        axis.axvline(0, color="#777777", linewidth=0.8, linestyle="--")
        axis.set_title("Function Visualization")
        axis.set_xlabel("x")
        axis.set_ylabel("f(x)")
        axis.grid(True, alpha=0.25)
        axis.legend(loc="upper right")

        canvas = FigureCanvasTkAgg(figure, master=plot_window)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    def export_results(self) -> None:
        if not self.last_result and not self.last_comparison:
            self._show_error("Run a method first before exporting the results.")
            return

        file_path = filedialog.asksaveasfilename(
            title="Export Root Finding Results",
            defaultextension=".csv",
            filetypes=[("CSV File", "*.csv"), ("Text File", "*.txt")],
        )
        if not file_path:
            return

        target = Path(file_path)
        if target.suffix.lower() == ".txt":
            self._export_text(target)
        else:
            self._export_csv(target)

        messagebox.showinfo("Export Complete", f"Results exported to:\n{target}")

    def _export_text(self, path: Path) -> None:
        lines: list[str] = []
        if self.last_result:
            lines.extend(self._format_result_text(self.last_result))
            lines.append("")

        if self.last_comparison:
            lines.append("Comparison Summary")
            for result in self.last_comparison:
                lines.append(
                    f"{result.method}: root={result.root:.10f}, iterations={result.iterations}, "
                    f"converged={result.converged}"
                )

        path.write_text("\n".join(lines), encoding="utf-8")

    def _export_csv(self, path: Path) -> None:
        result = self.last_result or (self.last_comparison[0] if self.last_comparison else None)
        if result is None:
            raise MethodInputError("No iteration data is available to export.")

        with path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)
            writer.writerow(["Method", result.method])
            writer.writerow(["Root", f"{result.root:.10f}"])
            writer.writerow(["Iterations", result.iterations])
            writer.writerow(["Converged", result.converged])
            writer.writerow([])
            writer.writerow(["Iteration", "Estimate", "f(x)", "Error", "Details"])
            for record in result.records:
                writer.writerow(
                    [
                        record.iteration,
                        f"{record.estimate:.10f}",
                        f"{record.function_value:.10f}",
                        "" if record.error is None else f"{record.error:.10f}",
                        record.details,
                    ]
                )

    def clear_output(self) -> None:
        self.last_result = None
        self.last_comparison = []
        self.method_var.set("Method: -")
        self.root_var.set("Root: -")
        self.iterations_var.set("Iterations: -")
        self.status_var.set("Status: Waiting for input")

        for row_id in self.table.get_children():
            self.table.delete(row_id)

        self._write_log("Output cleared.\n")

    def _display_result(self, result: RootResult, expression: str) -> None:
        self.method_var.set(f"Method: {result.method}")
        self.root_var.set(f"Root: {result.root:.10f}")
        self.iterations_var.set(f"Iterations: {result.iterations}")
        status = "Converged" if result.converged else "Stopped without convergence"
        self.status_var.set(f"Status: {status}")

        for row_id in self.table.get_children():
            self.table.delete(row_id)

        for record in result.records:
            error_text = "-" if record.error is None else f"{record.error:.6g}"
            self.table.insert(
                "",
                "end",
                values=(
                    record.iteration,
                    f"{record.estimate:.10f}",
                    f"{record.function_value:.10f}",
                    error_text,
                    record.details,
                ),
            )

        self._write_log("\n".join(self._format_result_text(result, expression)))

    def _format_result_text(self, result: RootResult, expression: str | None = None) -> list[str]:
        lines = []
        if expression:
            lines.append(f"Equation: f(x) = {expression}")
        lines.extend(
            [
                f"Method: {result.method}",
                f"Root approximation: {result.root:.10f}",
                f"Iterations used: {result.iterations}",
                f"Converged: {'Yes' if result.converged else 'No'}",
                f"Message: {result.message}",
                "",
                "Step-by-step iteration summary:",
            ]
        )

        for record in result.records:
            error_text = "-" if record.error is None else f"{record.error:.6g}"
            lines.append(
                f"Iter {record.iteration}: x = {record.estimate:.10f}, "
                f"f(x) = {record.function_value:.10f}, error = {error_text}, {record.details}"
            )

        return lines

    def _show_error(self, message: str) -> None:
        self.status_var.set("Status: Input error")
        messagebox.showerror("Input Error", message)
        self._write_log(f"Error: {message}")

    def _write_log(self, message: str) -> None:
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.insert("end", message.strip() + "\n")
        self.log_text.configure(state="disabled")


def main() -> None:
    root = tk.Tk()
    RootFindingApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
