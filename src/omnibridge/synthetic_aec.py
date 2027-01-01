"""In-memory read-only AEC contract fixtures. No desktop, files or network.

This is deliberately not authentication for a native CAD project. The local
operator grants known, original fictional fixtures when launching stdio MCP.
"""
from __future__ import annotations

from collections import Counter, deque
from dataclasses import dataclass
from threading import Lock
from types import MappingProxyType


@dataclass(frozen=True)
class Element:
    category: str
    identity: bool = True
    classification: bool = True
    quantity: bool = True


@dataclass(frozen=True)
class Project:
    project_id: str
    revision: str
    name: str
    elements: tuple[Element, ...]

    def identity(self) -> dict:
        return {"project_id": self.project_id, "revision": self.revision, "name": self.name}


_PAVILION = Project("synthetic-pavilion", "pav-r1", "Fictional Garden Pavilion", (
    Element("Wall"), Element("Wall"), Element("Wall"), Element("Wall"),
    Element("Door", classification=False), Element("Window", quantity=False),
))
_STUDIO = Project("synthetic-studio", "studio-r2", "Fictional Design Studio", (
    Element("Wall"), Element("Wall"), Element("Wall", identity=False), Element("Slab"),
))
_FIXTURES = MappingProxyType({p.project_id: p for p in (_PAVILION, _STUDIO)})
OPERATIONS = frozenset({"list_projects", "project_summary", "element_counts", "ifc_readiness", "audit_summary", "batch_readiness"})
AUDIT_LIMIT = 128


def valid_batch_targets(targets: object) -> bool:
    """Check the exact bounded raw shape before SDK or session processing."""
    return (type(targets) is list and len(targets) == 2
            and all(type(target) is dict and set(target) == {"project_id", "revision"}
                    and all(type(value) is str and 0 < len(value) <= 64
                            for value in target.values()) for target in targets))


class QueryDenied(ValueError):
    """Controlled denial; never include caller data in its message."""


class SyntheticSession:
    def __init__(self, grants: tuple[str, ...]):
        if (not grants or len(grants) > len(_FIXTURES)
                or any(type(p) is not str or p not in _FIXTURES for p in grants)
                or len(set(grants)) != len(grants)):
            raise ValueError("Invalid synthetic project grant.")
        self._grants = tuple(grants)
        self._audit: deque[dict] = deque(maxlen=AUDIT_LIMIT)
        self._sequence = 0
        self._lock = Lock()

    def _record(self, operation: str, outcome: str) -> None:
        self._sequence += 1
        self._audit.append({"sequence": self._sequence, "operation": operation, "outcome": outcome})

    def record_wire_denial(self) -> None:
        """Record an invalid raw request without saving any caller fields."""
        with self._lock:
            self._record("unknown", "denied")

    def query(self, *, app: str, code: str, operation: str | None,
              project_id: str | None, revision: str | None,
              timeout_s: int, instance: int | None,
              targets: list[dict[str, str]] | None = None) -> dict:
        # No caller-supplied values are forwarded to any adapter or interpreter.
        op = operation if type(operation) is str and operation in OPERATIONS else "unknown"
        with self._lock:
            try:
                if (app != "archicad" or type(code) is not str or code != ""
                        or instance is not None or type(timeout_s) is not int or timeout_s != 120
                        or op == "unknown"):
                    raise QueryDenied("Synthetic query denied.")
                if op == "batch_readiness":
                    if project_id is not None or revision is not None or not valid_batch_targets(targets):
                        raise QueryDenied("Synthetic query denied.")
                    result = self._batch(targets)
                else:
                    if targets is not None:
                        raise QueryDenied("Synthetic query denied.")
                    result = self._dispatch(op, project_id, revision)
            except QueryDenied:
                self._record(op, "denied")
                raise
            self._record(op, "allowed")
            return {"synthetic": True, "operation": op, **result}

    def _dispatch(self, op: str, project_id: str | None, revision: str | None) -> dict:
        if op in ("list_projects", "audit_summary"):
            if project_id is not None or revision is not None:
                raise QueryDenied("Synthetic query denied.")
            if op == "list_projects":
                return {"projects": [_FIXTURES[p].identity() for p in self._grants]}
            return {"events": [dict(event) for event in self._audit]}
        return self._project_result(op, self._authorized_project(project_id, revision))

    def _authorized_project(self, project_id: str | None, revision: str | None) -> Project:
        if type(project_id) is not str or project_id not in self._grants or type(revision) is not str:
            raise QueryDenied("Synthetic query denied.")
        project = _FIXTURES[project_id]
        if revision != project.revision:
            raise QueryDenied("Synthetic query denied.")
        return project

    def _batch(self, targets: list[dict[str, str]]) -> dict:
        # No result computation until all requested project/revision pairs are authorized.
        if targets[0]["project_id"] == targets[1]["project_id"]:
            raise QueryDenied("Synthetic query denied.")
        projects = tuple(self._authorized_project(target["project_id"], target["revision"])
                         for target in targets)
        return {"results": [
            {"project_id": project.project_id, "revision": project.revision,
             "summary": self._project_result("project_summary", project),
             "counts": self._project_result("element_counts", project)["counts"],
             "readiness": self._project_result("ifc_readiness", project)}
            for project in projects
        ]}

    @staticmethod
    def _project_result(op: str, project: Project) -> dict:
        identity = {"project_id": project.project_id, "revision": project.revision}
        if op == "project_summary":
            return {**identity, "name": project.name, "units": "m", "element_count": len(project.elements)}
        if op == "element_counts":
            return {**identity, "counts": dict(Counter(e.category for e in project.elements))}
        if op == "ifc_readiness":
            return {**identity, "missing_identity": sum(not e.identity for e in project.elements),
                    "missing_classification": sum(not e.classification for e in project.elements),
                    "missing_quantity": sum(not e.quantity for e in project.elements),
                    "validation_status": "not validated"}
        raise QueryDenied("Synthetic query denied.")
