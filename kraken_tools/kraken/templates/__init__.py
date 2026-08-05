"""Project scaffolding templates for Kraken Tools."""

from kraken.templates.base import (
    PROJECT_TEMPLATES,
    ProjectTemplate,
    all_templates,
    register_template,
    search_templates,
)

__all__ = [
    "ProjectTemplate",
    "PROJECT_TEMPLATES",
    "register_template",
    "all_templates",
    "search_templates",
]

# Import template definitions so they register themselves.
from kraken.templates import defs  # noqa: E402,F401
