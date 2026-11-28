"""Command-line calculator implementation."""

from __future__ import annotations

import argparse
import ast
import math
import operator
import sys
from typing import Callable


BINARY_OPERATORS: dict[type[ast.operator], Callable[[float, float], float]] = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

UNARY_OPERATORS: dict[type[ast.unaryop], Callable[[float], float]] = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

CONSTANTS = {"pi": math.pi, "e": math.e, "tau": math.tau}

FUNCTIONS = {
    "abs": abs,
    "sqrt": math.sqrt,
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "log": math.log,
    "log10": math.log10,
    "exp": math.exp,
    "floor": math.floor,
    "ceil": math.ceil,
}


def evaluate(expression: str) -> float:
    """Safely evaluate a numeric expression."""
    if not expression or not expression.strip():
        raise ValueError("empty expression")

    try:
        tree = ast.parse(expression, mode="eval")
    except SyntaxError as exc:
        raise ValueError("invalid expression") from exc

    def visit(node: ast.AST) -> float:
        if isinstance(node, ast.Expression):
            return visit(node.body)
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                return node.value
            raise ValueError("only numbers are allowed")
        if isinstance(node, ast.Name):
            if node.id in CONSTANTS:
                return CONSTANTS[node.id]
            raise ValueError(f"unknown name: {node.id}")
        if isinstance(node, ast.BinOp):
            operation = BINARY_OPERATORS.get(type(node.op))
            if operation is None:
                raise ValueError("unsupported operator")
            left = visit(node.left)
            right = visit(node.right)
            try:
                return operation(left, right)
            except ZeroDivisionError as exc:
                raise ValueError("division by zero") from exc
        if isinstance(node, ast.UnaryOp):
            operation = UNARY_OPERATORS.get(type(node.op))
            if operation is None:
                raise ValueError("unsupported unary operator")
            return operation(visit(node.operand))
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id not in FUNCTIONS:
                raise ValueError("unsupported function")
            if node.keywords:
                raise ValueError("keyword arguments are not allowed")
            arguments = [visit(argument) for argument in node.args]
            try:
                return FUNCTIONS[node.func.id](*arguments)
            except (TypeError, ValueError, OverflowError) as exc:
                raise ValueError(str(exc)) from exc
        raise ValueError("unsupported expression")

    try:
        result = visit(tree)
    except (ArithmeticError, OverflowError) as exc:
        raise ValueError("calculation error") from exc

    if isinstance(result, complex):
        raise ValueError("complex numbers are not supported")
    if not math.isfinite(result):
        raise ValueError("result is not finite")
    return float(result)


def format_result(value: float) -> str:
    """Format whole numbers without a trailing decimal point."""
    if value.is_integer():
        return str(int(value))
    return str(value)


def calculate_once(expression: str) -> int:
    try:
        print(format_result(evaluate(expression)))
        return 0
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


def interactive() -> int:
    print("Python Calculator (type 'exit' or 'quit' to leave)")
    print("Operations: + - * / // % ** | Functions: sqrt, sin, cos, tan, log, abs")

    while True:
        try:
            expression = input("calc> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0

        if expression.lower() in {"exit", "quit", "q"}:
            return 0
        if expression.lower() in {"help", "?"}:
            print("Operations: + - * / // % **")
            print("Constants: pi, e, tau")
            print("Functions: abs, sqrt, sin, cos, tan, log, log10, exp, floor, ceil")
            continue

        try:
            print(format_result(evaluate(expression)))
        except ValueError as exc:
            print(f"Error: {exc}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="A safe command-line calculator")
    parser.add_argument("expression", nargs="*", help="Expression to evaluate")
    args = parser.parse_args(argv)

    if args.expression:
        return calculate_once(" ".join(args.expression))
    return interactive()


if __name__ == "__main__":
    raise SystemExit(main())
