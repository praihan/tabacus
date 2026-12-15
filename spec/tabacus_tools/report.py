"""Build a short human digest and reusable evidence from the same verified runs."""

from collections.abc import Iterable
from dataclasses import asdict
from textwrap import shorten
from typing import Any

from casebook.results import Rejected, RunResult, Snapshot

from . import evidence
from .catalog import Verification
from .research import Finding, Point

type Digest = dict[str, Any]
_LABELS = {
    "surprise": "Member surprise",
    "contradiction": "Rule conflict",
    "ambiguity": "Rule ambiguity",
    "coverage": "Casebook gap",
}


def _ledger(state: Snapshot) -> Digest:
    return {
        "members": {str(m.id): m.name for m in state.balances},
        "balances_cents": {str(m.id): b.cents for m, b in state.balances.items()},
        "suggestions": [
            {"from_id": t.sender.id, "to_id": t.recipient.id, "amount_cents": t.amount.cents}
            for t in state.suggestions
        ],
    }


def _point(point: Point, result: RunResult) -> Digest:
    final = result.final[point.group_key]
    state = final
    facts = asdict(point)
    if point.event is not None and point.member_id is not None:
        step = evidence.focus_step(result, point.group_key, point.event, point.member_id)
        state = step.after
        facts.update(
            phase=step.location.phase,
            step=step.location.number,
            observation=type(step.observation).__name__,
            passed=step.passed,
            committed=step.before is not step.after,
        )
        if isinstance(step.observation, Rejected):
            facts["reason"] = step.observation.reason
        if len(result.initial) > 1:
            # Other Circles may settle later. Project them at this exact step.
            circles = dict(result.initial)
            for prior in result.steps:
                if prior is step:
                    break
                circles[prior.location.group_key] = prior.after
            facts["other_circles"] = {
                k: _ledger(v) for k, v in circles.items() if k != point.group_key
            }
    return {
        **facts,
        **_ledger(state),
        "payments": [
            {
                "id": key,
                "from_id": p.sender.id,
                "to_id": p.recipient.id,
                "amount_cents": p.amount.cents,
                "day": p.day.value.isoformat(),
            }
            for key, p in state.payments.items()
        ],
        "final_payment_count": len(final.payments),
    }


def _record(item: Finding, runs: list[RunResult]) -> Digest:
    points = evidence.select(item, runs)
    return {
        "number": item.number,
        "source": f"spec/exploration/findings/{item.path.parent.name}/finding.md",
        "priority": item.priority,
        "kind": item.kind,
        "areas": list(item.areas),
        "headline": item.title,
        "expectation_source": item.expectation_source,
        "sections": {k.lower(): " ".join(v.split()) for k, v in item.sections.items()},
        "case_ids": [r.story_id for r in runs],
        "example": _point(*points[0]),
        "control": _point(*points[1]) if item.control else None,
    }


def build(checked: Verification, highlights: Iterable[int] = (), *, boundary: str = "") -> Digest:
    """Only changed, reproducible evidence can become a highlight. Preserve every issue."""
    broken = {i.number for i in checked.issues}
    changed = [n for n in checked.repeated if n not in broken]
    selected = list(highlights)
    if (
        len(selected) > 3
        or len(set(selected)) != len(selected)
        or set(selected) - set(checked.repeated)
    ):
        raise ValueError("Select at most three distinct changed findings.")
    if not selected:
        selected = sorted(changed, key=lambda n: (checked.index.finding(n).priority, n))[:3]
    shown = [n for n in selected if n not in broken]
    review_first = shown[0] if shown else None
    if checked.issues:
        review_first = checked.issues[0].number
    opened = checked.index.findings.keys()
    results = [r for runs in checked.runs.values() for r in runs]
    return {
        "schema_version": 2,
        "verification": {
            "all_open_checked": opened <= checked.runs.keys() and not broken.intersection(opened),
            "open_cases_checked": len(results),
            "open_cases_passed": sum(r.passed for r in results),
            "reproduced_cases": sum(len(checked.runs[n]) for n in changed),
            "issues": [asdict(i) for i in checked.issues],
        },
        "changed": list(checked.repeated),
        "highlights": [_record(checked.index.finding(n), checked.runs[n]) for n in shown],
        "other_findings": [
            _record(checked.index.finding(n), checked.runs[n]) for n in changed if n not in shown
        ],
        "boundary": boundary.strip(),
        "review_first": review_first,
    }


def text(digest: Digest) -> str:
    """Render at most three highlights and one next action. Keep traces in the JSON."""
    checks = digest["verification"]
    issues = checks["issues"]
    lines = []
    if issues:
        first = issues[0]
        reason = shorten(first["message"].splitlines()[-1], width=180, placeholder="…")
        lines.append(
            f"Verification needs attention ({len(issues)}). "
            f"{first['number']:03d} · {first['kind']} · {reason}"
        )
    elif not checks["all_open_checked"]:
        lines.append("Open verification incomplete.")
    if unfinished := digest.get("incomplete"):
        first = unfinished[0]
        lines.append(
            f"Unfinished probes ({len(unfinished)}). Attempt {first['attempt']} "
            f"· {first['outcome']} · {first['evidence']}"
        )
    for item in digest["highlights"]:
        lines.append(
            f"{item['number']:03d} · {_LABELS[item['kind']]} · {item['headline']}\n"
            f"{item['sections']['takeaway']}"
        )
    if not digest["highlights"]:
        lines.append(digest["boundary"] or "No new verified finding.")
    if digest["review_first"]:
        lines.append(f"Start with $tabacus-review {digest['review_first']:03d}.")
    counts = []
    if reproduced := checks["reproduced_cases"]:
        counts.append(f"{reproduced} {'case' if reproduced == 1 else 'cases'} reproduced.")
    if checks["open_cases_checked"]:
        counts.append(
            f"{checks['open_cases_passed']}/{checks['open_cases_checked']} open cases passed."
        )
    if counts:
        lines.append(" ".join(counts))
    return "\n\n".join(lines)
