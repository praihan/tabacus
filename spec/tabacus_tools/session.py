"""Local checkpoints for one exploration writer. Only completed findings enter Git."""

import json
import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import asdict, dataclass, field, replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

from . import catalog, report, research

GOALS = ("member", "rules", "coverage")
OUTCOMES = ("new", "extended", "duplicate", "negative", "empty", "blocked", "partial", "failed")


def _folder(name: str) -> Path:
    if not re.fullmatch(research.SLUG, name):
        raise ValueError("Use a short lowercase slug for a session or finding.")
    return research.ROOT / "runs" / name


def _save(path: Path, data: object) -> None:
    temporary = path.with_suffix(".tmp")
    temporary.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    temporary.replace(path)


@dataclass(frozen=True)
class Attempt:
    goal: str
    question: str
    bound: str = ""
    target: str | None = None
    creating: bool = False
    outcome: str | None = None
    evidence: str = ""

    def __post_init__(self) -> None:
        if self.target is not None and not re.fullmatch(
            rf"[0-9]{{3,}}-{research.SLUG}", self.target
        ):
            raise ValueError("Invalid checkpoint target.")


@dataclass
class Session:
    """Attempts keep their one-based position across restarts, including the current lead."""

    name: str
    topic: str
    revision: str
    deadline: str | None
    attempts: list[Attempt] = field(default_factory=list)

    @property
    def folder(self) -> Path:
        return _folder(self.name)

    @property
    def finished(self) -> bool:
        return (self.folder / "digest.json").exists()

    @property
    def remaining(self) -> timedelta | None:
        """Time left against the original UTC deadline, negative if overdue."""
        if self.deadline is None:
            return None
        return datetime.fromisoformat(self.deadline) - datetime.now(UTC)

    @property
    def pending(self) -> Attempt | None:
        if self.attempts and self.attempts[-1].outcome is None:
            return self.attempts[-1]
        return None

    @property
    def next_goal(self) -> str:
        counts = Counter(a.goal for a in self.attempts)
        return min(GOALS, key=lambda g: counts[g])

    def _save(self) -> None:
        _save(self.folder / "session.json", asdict(self))

    def _current(self) -> Attempt:
        current = self.pending
        if self.finished or not current:
            raise ValueError("No unfinished attempt.")
        return current

    def begin(self, question: str, *, goal: str | None = None, bound: str = "") -> None:
        """Save the hypothesis and planned bounds before doing work."""
        if self.finished or self.pending:
            raise ValueError("Session finished or an attempt is still pending.")
        remaining = self.remaining
        if remaining is not None and remaining <= timedelta(0):
            raise ValueError("Deadline reached. Finish this session.")
        if not question.strip() or (goal is not None and goal not in GOALS):
            raise ValueError(f"Supply a question and a goal from {GOALS}.")
        self.attempts.append(Attempt(goal or self.next_goal, question, bound))
        self._save()

    def checkpoint(self, bound: str) -> None:
        """Record the completed portion of a long probe and where to resume it."""
        self.attempts[-1] = replace(self._current(), bound=bound)
        self._save()

    def prepare(self, target: int | str) -> Path:
        """Checkpoint an existing number or stage a new slug outside the public index."""
        current = self._current()
        if current.target is None:
            index = research.read_index()
            if isinstance(target, str):
                if not re.fullmatch(research.SLUG, target):
                    raise ValueError("Supply a lowercase finding slug.")
                name = f"{index.next_number:03d}-{target}"
                current = replace(current, target=name, creating=True)
            else:
                current = replace(current, target=index.finding(target).path.parent.name)
            self.attempts[-1] = current
            self._save()
        name = current.target
        assert name is not None
        number, slug = name.split("-", 1)
        if target != (slug if current.creating else int(number)):
            raise ValueError(f"Already working on {name}.")
        destination = research.ROOT / "findings" / name
        if current.creating and not destination.exists():
            stage = self.folder / name
            stage.mkdir(exist_ok=True)
            return stage
        if not destination.is_dir() or (self.folder / name).exists():
            raise ValueError(f"Reconcile the saved target {name} before resuming.")
        return destination

    def complete(self, outcome: str, evidence: str) -> None:
        """Publish one complete draft, or log a result without allocating a finding."""
        current = self._current()
        if outcome not in OUTCOMES or not evidence.strip():
            raise ValueError(f"Supply evidence and an outcome from {OUTCOMES}.")
        if outcome in ("new", "extended"):
            if current.target is None or current.creating != (outcome == "new"):
                raise ValueError("Prepare the corresponding new or existing finding first.")
            name = current.target
            number = int(name.split("-", 1)[0])
            stage = self.folder / name
            if current.creating and stage.exists():
                index = research.read_index()
                item = research.read_finding(stage)
                if item.number != index.next_number:
                    raise ValueError(f"Check the next available number for {name}.")
                destination = research.ROOT / "findings" / name
                destination.parent.mkdir(exist_ok=True)
                stage.rename(destination)
            # A crash after rename leaves the completed folder and the same pending key.
            index = research.read_index()
            if index.finding(number).path.parent.name != name:
                raise ValueError(f"Finding {name} moved during exploration.")
            if current.creating:
                _save(research.ROOT / "last-number", index.next_number - 1)
        self.attempts[-1] = replace(current, outcome=outcome, evidence=evidence)
        self._save()

    def finish(self, highlights: Iterable[int] = (), *, boundary: str = "") -> report.Digest:
        """Verify once at close. A finished session always returns its original digest."""
        path = self.folder / "digest.json"
        if self.finished:
            return json.loads(path.read_text(encoding="utf-8"))
        if self.pending:
            raise ValueError("Finish or mark the pending attempt partial first.")
        changed = {
            int(a.target.split("-", 1)[0])
            for a in self.attempts
            if a.target and a.outcome in ("new", "extended")
        }
        if not changed and not boundary.strip():
            raise ValueError("Summarize the strongest tested boundary and its limit.")
        digest = report.build(catalog.verify(changed), highlights, boundary=boundary)
        digest.update(
            session=self.name,
            topic=self.topic,
            base_revision=self.revision,
            outcomes=dict(Counter(a.outcome for a in self.attempts)),
            incomplete=[
                {"attempt": i, "outcome": a.outcome, "evidence": a.evidence, "bound": a.bound}
                for i, a in enumerate(self.attempts, 1)
                if a.outcome in ("failed", "partial")
            ],
        )
        _save(path, digest)
        return digest


def start(name: str, *, revision: str, topic: str = "", minutes: int | None = None) -> Session:
    """Create a unique checkpoint. A duration sets one deadline for every later resume."""
    if minutes is not None and (type(minutes) is not int or minutes <= 0):
        raise ValueError("Supply a positive duration in minutes.")
    deadline = (datetime.now(UTC) + timedelta(minutes=minutes)).isoformat() if minutes else None
    session = Session(name, topic, revision, deadline)
    session.folder.mkdir(parents=True, exist_ok=False)
    session._save()
    return session


def resume(name: str | None = None) -> Session:
    """Load a named session or the last unfinished one. Preserve the original deadline."""
    if name is None:
        runs = research.ROOT / "runs"
        candidates = [
            p for p in runs.glob("*/session.json") if not (p.parent / "digest.json").exists()
        ]
        if not candidates:
            raise ValueError("No unfinished exploration session.")
        name = max(candidates, key=lambda p: (p.stat().st_mtime_ns, p.parent.name)).parent.name
    data = json.loads((_folder(name) / "session.json").read_text(encoding="utf-8"))
    if data["name"] != name:
        raise ValueError("Checkpoint name mismatch.")
    data["attempts"] = [Attempt(**fields) for fields in data["attempts"]]
    return Session(**data)
