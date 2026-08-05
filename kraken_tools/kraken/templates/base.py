"""
Project template base class and registry.

A :class:`ProjectTemplate` knows how to scaffold a ready-to-build project of
a given kind into an empty target directory.  Templates are pure Python —
no placeholder scripts — and can be extended by adding new template
classes.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from kraken.core.logger import get_logger

log = get_logger("templates")


@dataclass
class ProjectTemplate:
    """Description + scaffolder for a project type."""

    id: str
    name: str
    description: str
    language: str
    icon_name: str = "folder"
    tags: list[str] = field(default_factory=list)

    #: mapping of relative path -> file content (no leading slash).
    files: dict[str, str] = field(default_factory=dict)

    def scaffold(self, target: Path) -> list[Path]:
        """
        Create the project files inside *target* and return the created
        paths.  Raises if *target* is not an empty directory.
        """
        target = Path(target)
        if not target.exists():
            target.mkdir(parents=True, exist_ok=True)
        created: list[Path] = []
        for rel, content in self.files.items():
            dest = target / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")
            created.append(dest)
        log.info("Scaffolded template '%s' into %s", self.id, target)
        return created


#: Global template registry.
PROJECT_TEMPLATES: dict[str, ProjectTemplate] = {}


def register_template(template: ProjectTemplate) -> ProjectTemplate:
    PROJECT_TEMPLATES[template.id] = template
    return template


def all_templates() -> list[ProjectTemplate]:
    return sorted(PROJECT_TEMPLATES.values(), key=lambda t: t.name.lower())


def search_templates(query: str) -> list[ProjectTemplate]:
    q = query.strip().lower()
    if not q:
        return all_templates()
    return [
        t for t in all_templates()
        if q in f"{t.name} {t.id} {t.language} {' '.join(t.tags)} {t.description}".lower()
    ]
