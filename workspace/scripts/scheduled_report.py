"""Plain scheduled reports. The native Discord adapter renders this text as a card."""
from __future__ import annotations

from datetime import datetime

OK = "OK"
RECOVERED = "Back to normal"
ATTENTION = "Attention"
ACTION = "Action needed"


def report_stamp(at: datetime | None = None) -> str:
    moment = (at or datetime.now()).astimezone()
    return moment.strftime("%a %-d %b · Status at %H:%M")


def scheduled_report(area: str, summary: str, *, status: str = OK, next_step: str = "",
                     fields: tuple[tuple[str, str], ...] = (), at: datetime | None = None) -> str:
    if status not in (OK, RECOVERED, ATTENTION, ACTION) or (status == ACTION) != bool(next_step.strip()):
        raise ValueError("Only an actionable report needs a next step")
    if not area.strip() or not summary.strip():
        raise ValueError("A report needs an area and a result")
    stamp = report_stamp(at)
    lines = [f"**{area}** · {status} · {stamp}", summary.strip()]
    if next_step:
        lines.append(f"**Next:** {next_step.strip()}")
    lines.extend(f"- {name}: {value}" for name, value in fields if value)
    return "\n".join(lines)
