"""One JSON object per completed bound, including results with no eligible trials."""

import json
from dataclasses import asdict, dataclass

from ._balances import SEED


@dataclass(frozen=True)
class Result:
    search: str
    bounds: dict[str, object]
    denominator: str
    measures: dict[str, object]
    examples: object = None

    def line(self) -> str:
        """Keep the denominator explicit. No eligible comparison is inconclusive."""
        row = asdict(self)
        row["status"] = "measured" if self.measures[self.denominator] else "empty"
        if self.bounds.get("sample") is not None:
            row["bounds"]["seed"] = SEED
        return json.dumps(row, sort_keys=True, ensure_ascii=False, allow_nan=False)


def show(result: Result) -> None:
    print(result.line(), flush=True)
