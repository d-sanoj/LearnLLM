"""aiservice: a tiny package demonstrating src layout."""

__version__ = "0.1.0"


def greeting(name: str = "world") -> str:
    return f"Hello, {name}!"


def main() -> None:
    print(greeting())
