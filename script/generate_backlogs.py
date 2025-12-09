from __future__ import annotations

import csv
import datetime as dt
import os
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from gql import Client, gql
from gql.transport.httpx import HTTPXTransport

GITLAB_URL = "https://gitlab.info.uqam.ca/api/graphql"
MILESTONE_NAME = "Sprint 1"


# ---------------------------
# Utilities
# ---------------------------
def parse_date(d: str) -> dt.date:
    return dt.datetime.fromisoformat(d).date()


def daterange(start: dt.date, end: dt.date):
    cur = start
    while cur <= end:
        yield cur
        cur += dt.timedelta(days=1)


def parse_human_time_to_seconds(h: str | None) -> int:
    """
    Best-effort parse a "humanTimeEstimate" string like "1h 30m" or "2h" to seconds.
    If parsing fails, returns 0.
    """
    if not h:
        return 0
    # Basic parsing: match number + unit sequences
    total = 0
    pattern = re.compile(r"(\d+)\s*(w|d|h|m|s)?")
    unit_map = {"w": 7 * 24 * 3600, "d": 24 * 3600, "h": 3600, "m": 60, "s": 1, None: 1}
    for match in pattern.finditer(h):
        qty = int(match.group(1))
        unit = match.group(2)
        total += qty * unit_map.get(unit, 1)
    return total


def format_gitlab_duration(seconds: int | float | None) -> str | None:
    """Convert a duration in seconds into GitLab-style time notation (e.g., 1w2d7h2m).
    Returns None if the duration is 0 or None.
    """
    if not seconds or seconds <= 0:
        return None

    units = [
        ("w", 7 * 24 * 3600),
        ("d", 24 * 3600),
        ("h", 3600),
        ("m", 60),
    ]

    remaining = int(seconds)
    parts = []
    for symbol, unit_seconds in units:
        value, remaining = divmod(remaining, unit_seconds)
        if value:
            parts.append(f"{value}{symbol}")

    return "".join(parts) if parts else None


def safe_get(d: dict, *keys, default=None):
    cur = d
    for k in keys:
        if cur is None:
            return default
        cur = cur.get(k)
    return cur if cur is not None else default


# ---------------------------
# Data classes
# ---------------------------
@dataclass
class TimeLog:
    spent_at: dt.date
    time_spent_seconds: int
    user_name: str | None

    @classmethod
    def from_graphql_node(cls, node: dict[str, Any]):
        sa = node.get("spentAt")
        # GraphQL might give an ISO date string
        spent_at = parse_date(sa) if sa else None
        ts = node.get("timeSpent") or 0
        # timeSpent may already be seconds or string; attempt int cast
        try:
            ts_int = int(ts)
        except Exception:
            ts_int = 0
        user_name = safe_get(node, "user", "name")
        return cls(spent_at=spent_at, time_spent_seconds=ts_int, user_name=user_name)


@dataclass
class IssueRecord:
    iid: str
    title: str
    sprint: int
    state: str
    closed_at: dt.date | None
    issue_type: str
    human_estimate: str | None
    estimate_seconds: int
    human_total_spent: str | None
    timelogs: list[TimeLog] = field(default_factory=list)
    assignees: list[str] = field(default_factory=list)
    commenters: list[str] = field(default_factory=list)
    participants: list[str] = field(default_factory=list)

    @classmethod
    def from_graphql_node(cls, node: dict[str, Any], sprint: int):
        iid = str(node.get("iid"))
        title = node.get("title", "")
        h_est = node.get("humanTimeEstimate")
        state = node.get("state")
        estimate_seconds = parse_human_time_to_seconds(h_est)
        h_total = node.get("humanTotalTimeSpent")
        spr = sprint
        state = node.get("state")
        c_at = node.get("closedAt")
        closed_at = parse_date(c_at) if c_at else None
        issue_type = node.get("type")

        # collect assignees/commenters/participants
        assignees = [
            n.get("name")
            for n in safe_get(node, "assignees", "nodes", default=[]) or []
            if n.get("name")
        ]
        commenters = [
            n.get("name")
            for n in safe_get(node, "commenters", "nodes", default=[]) or []
            if n.get("name")
        ]
        participants = [
            n.get("name")
            for n in safe_get(node, "participants", "nodes", default=[]) or []
            if n.get("name")
        ]

        # timelogs
        timelogs_nodes = safe_get(node, "timelogs", "nodes", default=[]) or []
        timelogs = []
        for tn in timelogs_nodes:
            tl = TimeLog.from_graphql_node(tn)
            if tl.spent_at:
                timelogs.append(tl)

        return cls(
            iid=iid,
            title=title,
            human_estimate=h_est,
            estimate_seconds=estimate_seconds,
            human_total_spent=h_total,
            timelogs=timelogs,
            assignees=assignees,
            commenters=commenters,
            participants=participants,
            sprint=spr,
            state=state,
            closed_at=closed_at,
            issue_type=issue_type,
        )

    def all_names_set(self) -> set:
        """Aggregate unique names from assignees/commenters/participants/timelogs users."""
        names = set()
        names.update(n for n in self.assignees if n)
        names.update(n for n in self.commenters if n)
        names.update(n for n in self.participants if n)
        names.update(t.user_name for t in self.timelogs if t.user_name)
        return names

    def timelogs_by_date(self) -> dict[dt.date, int]:
        """Sum of time_spent by exact spent_at date."""
        by_date = {}
        for tl in self.timelogs:
            by_date.setdefault(tl.spent_at, 0)
            by_date[tl.spent_at] += tl.time_spent_seconds
        return by_date

    def timelogs_by_user(self) -> dict[str, int]:
        by_user = {}
        for tl in self.timelogs:
            if not tl.user_name:
                continue
            by_user.setdefault(tl.user_name, 0)
            by_user[tl.user_name] += tl.time_spent_seconds
        return by_user

    def total_timelogs(self) -> int:
        time = 0
        for tl in self.timelogs:
            time += tl.time_spent_seconds
        return time


# ---------------------------
# Attribution / mapping logic
# ---------------------------
class Attributor:
    """
    Attribution engine that maps issue involvement to contributors.

    - contribs: ordered list of contributor display names
    - attribution() returns a dict {contrib_name: fraction(0..1)} summing to 1.0 (or all zeros).
    """

    def __init__(self, contribs: list[str]):
        self.contribs = contribs

    def attribution_for_issue(self, issue: IssueRecord) -> dict[str, float]:
        names_found = issue.all_names_set()
        # intersection with contributors
        active = [c for c in self.contribs if c in names_found]

        result = {c: 0.0 for c in self.contribs}
        if not active:
            return result

        primary = self.contribs[0]

        #  Juste le assignee, on lui donne 100%
        if set(active) == {primary}:
            result[primary] = 1.0
            return result

        # Sinon, on donne 60% au assignee, et on split le 40% avec les autres
        if primary in active:
            result[primary] = 0.60
            others = [a for a in active if a != primary]
            if others:
                share_each = 0.40 / len(others)
                for o in others:
                    result[o] = share_each
            return result
        # pas de assignee? On va juste diviser également pour le moment
        share_each = 1.0 / len(active)
        for a in active:
            result[a] = share_each
        return result


# ---------------------------
# CSV writer / mapper
# ---------------------------
class CsvExporter:
    def __init__(
        self, out_path: str, start_date: dt.date, end_date: dt.date, contribs: list[str] | None
    ):
        self.out_path = out_path
        self.dates = list(daterange(start_date, end_date)) if start_date is not None else None
        self.contribs = contribs

    def header(self) -> list[str]:
        hdr = ["iid", "title"]
        # contributor pivot columns (percent allocation)
        for c in self.contribs:
            hdr.append(f"{c}")
        hdr.append("original_estimate")  # human readable
        # per-day columns: time left and time spent
        i = 1
        for _ in self.dates:
            hdr.append(f"left {i}")  # estimate minus cumulative up to that date (seconds)
            hdr.append(f"spent {i}")  # time spent on that date (seconds)
            i += 1
        hdr.append("Total tâche")
        for c in self.contribs:
            hdr.append(f"total {c}")
        return hdr

    def write_prod_backlog(self, issues):
        with open(self.out_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(
                [
                    "Numero",
                    "Type",
                    "Description",
                    "Complétion",
                    "Dépendances",
                    "Priorité",
                    "Sprint",
                    "Estimation initiale",
                    "Temps écoulé à date",
                    "Estimation temps à complétion",
                    "Statut",
                ]
            )

            for issue in issues:
                writer.writerow(
                    [
                        issue.iid,
                        issue.title,
                        issue.issue_type,
                        "",  # completion
                        "",  # deps
                        2,  # priorite
                        issue.sprint,
                        format_gitlab_duration(issue.estimate_seconds),
                        format_gitlab_duration(issue.total_timelogs()),  # calcul total a faire
                        0,  # estimations apres revision
                        format_gitlab_duration(issue.total_timelogs())
                        if issue.closed_at is not None
                        else "",  # total si complet
                        "complet"
                        if issue.closed_at is not None
                        else "en cours"
                        if issue.total_timelogs() > 0
                        else "non-débutée",
                    ]
                )

    def write(self, issues: list[IssueRecord], attributor: Attributor):
        # prepare totals accumulators
        per_date_total_spent = {d: 0 for d in self.dates}
        per_contrib_total = {c: 0 for c in self.contribs}

        rows = []
        for issue in issues:
            row = {}
            row["iid"] = issue.iid
            row["title"] = issue.title

            # attribution percentages
            attr = attributor.attribution_for_issue(issue)
            for c in self.contribs:
                row[f"{c}"] = round(attr.get(c, 0.0), 4)

            # original estimate display (human string)
            row["original_estimate"] = issue.human_estimate or ""

            # timelogs by date
            by_date = issue.timelogs_by_date()
            # cumulative
            cumulative = 0
            i = 1
            for d in self.dates:
                spent_today = by_date.get(d, 0)
                cumulative += spent_today
                # time left = estimate_seconds - cumulative
                time_left = issue.estimate_seconds - cumulative
                row[f"left {i}"] = time_left
                row[f"spent {i}"] = spent_today
                per_date_total_spent[d] += spent_today
                i += 1

            # contributor-specific time tally: use timelogs by user and map to fixed contributors
            by_user = issue.timelogs_by_user()
            #  calculate recored time per user
            for user_name, seconds in by_user.items():
                if user_name in per_contrib_total:
                    per_contrib_total[user_name] += seconds
                else:
                    pass

            issue_total_timelogs = sum(by_user.values())
            row["Total tâche"] = issue_total_timelogs
            for c in self.contribs:
                # allocate portion of issue_total_timelogs by attribution fraction
                alloc = issue_total_timelogs * attr.get(c, 0.0)
                per_contrib_total[c] += alloc
                row[f"total {c}"] = by_user.get(c, 0)

            rows.append(row)

        # Write CSV
        with open(self.out_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            hdr = self.header()
            writer.writerow(hdr)

            # Write each issue row in CSV column order
            for r in rows:
                out = [r.get("iid", ""), r.get("title", "")]
                for c in self.contribs:
                    out.append(r.get(f"{c}", 0.0))
                out.append(r.get("original_estimate", ""))
                i = 0
                for _d in self.dates:
                    out.append(format_gitlab_duration(r.get(f"left {i}", "")))
                    out.append(format_gitlab_duration(r.get(f"spent {i}", "")))
                    i += 1
                out.append(format_gitlab_duration(r.get("Total tâche")))
                for c in self.contribs:
                    out.append(format_gitlab_duration(r.get(f"total {c}")))
                writer.writerow(out)

        print(f"Wrote CSV to {self.out_path}")


def extract_issues_from_graphql_response(resp: dict[str, Any], sprint: int) -> list[IssueRecord]:
    print(resp)
    issues_nodes = safe_get(resp, "project", "issues", "nodes", default=[]) or []
    return [IssueRecord.from_graphql_node(n, sprint) for n in issues_nodes]


env_path = Path("./.env")
if env_path.exists():
    load_dotenv(dotenv_path=env_path)
else:
    print("ACCESS_TOKEN doit etre dans .env dans le dossier a partir du quel on execute ce script")
    sys.exit(1)
transport = HTTPXTransport(
    url=GITLAB_URL, headers={"Authorization": os.getenv("GITLAB_ACCESS_TOKEN")}, timeout=1000
)
client = Client(transport=transport)

query = gql(
    """
query($fullPath: ID!, $milestoneTitle: [String]) {
            project(fullPath: $fullPath) {
                issues(milestoneTitle: $milestoneTitle, state:all, first: 100) {
                  nodes {
                    commenters {
                      nodes {
                        name
                      }
                    }
                    assignees {
                      nodes {
                        name
                      }
                    }
                    timelogs {
                      nodes {
                        spentAt
                        timeSpent
                        user {
                          name
                        }
                      }
                    }
                    participants {
                      nodes {
                        name
                      }
                    }
                    humanTimeEstimate
                    humanTotalTimeSpent
                    iid
                    title
                    type
                    state
                    closedAt
                  }
                }
              }
   }
    """
)

milestones = [
    {
        "name": "Sprint 1",
        "start_date": parse_date("2025-10-14"),
        "end_date": parse_date("2025-11-04"),
    },
    {
        "name": "Sprint 2",
        "start_date": parse_date("2025-11-04"),
        "end_date": parse_date("2025-11-18"),
    },
    {
        "name": "Sprint 3",
        "start_date": parse_date("2025-11-18"),
        "end_date": parse_date("2025-12-09"),
    },
]

contributors = [
    "Arthure Gélinas",
    "Sanabria Florez, Andres Fernando",
    "Vanier, Louis",
    "Gagnon, Dany",
    "Tshimpangila Tshimanga, Sublime",
]

all_issues = []
curr_sprint = 1
# collect all issues in all milestones, generate the sprint backlog each time
for milestone in milestones:
    variable_values = {
        "fullPath": "gagnon.dany/inm5151-pp-a2025-equipe1",
        "milestoneTitle": milestone["name"],
    }
    issues = extract_issues_from_graphql_response(
        client.execute(query, variable_values=variable_values), curr_sprint
    )
    attributor = Attributor(contributors)
    csv_exporter = CsvExporter(
        f"{milestone['name']} backlog.csv",
        milestone["start_date"],
        milestone["end_date"],
        contributors,
    )
    csv_exporter.write(issues, attributor)
    all_issues += issues
    curr_sprint += 1

# and finally generate product backlog
prod_backlog_exporter = CsvExporter("Product backlog.csv", None, None, None)
prod_backlog_exporter.write_prod_backlog(all_issues)
