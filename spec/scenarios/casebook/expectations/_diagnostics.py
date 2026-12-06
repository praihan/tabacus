"""Comparisons and monetary formatting for expectation failure messages."""


def assert_equal[T](label: str, expected: T, actual: T) -> None:
    if actual != expected:
        raise AssertionError(f"Expected {label} to be {expected!r}, found {actual!r}.")


def format_amount(cents: int) -> str:
    whole, fraction = divmod(abs(cents), 100)
    return f"${whole:,}.{fraction:02d}"
