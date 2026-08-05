"""
About page: branding, version, tech stack and credits.
"""

from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QVBoxLayout

from kraken import __license__, __tagline__, __version__
from kraken.core.distro import detect_distribution
from kraken.plugins.base import REGISTRY
from kraken.ui import icons
from kraken.ui.pages.base import Page
from kraken.ui.theme import MUTED, NEON
from kraken.ui.widgets import section_label


class AboutPage(Page):
    title = "About Kraken Tools"
    subtitle = "A developer environment manager for Linux."

    def build_body(self) -> None:
        hero = QHBoxLayout()
        logo = QLabel()
        logo.setPixmap(icons.octopus_pixmap(110))
        logo.setFixedSize(120, 120)
        hero.addWidget(logo)
        col = QVBoxLayout()
        name = QLabel("KRAKEN TOOLS")
        name.setStyleSheet(
            f"font-size:30px;font-weight:900;color:{NEON};letter-spacing:2px;")
        tag = QLabel(f'"{__tagline__}"')
        tag.setObjectName("CardDesc")
        ver = QLabel(f"Version {__version__}")
        ver.setStyleSheet(f"color:{MUTED};font-size:13px;")
        col.addWidget(name)
        col.addWidget(tag)
        col.addWidget(ver)
        hero.addLayout(col, 1)
        self.add_body_widget(self._wrap(hero))

        self.add_body_widget(section_label("WHAT IT IS"))
        blurb = QLabel(
            "Kraken Tools is NOT an IDE and NOT a package manager. It is a "
            "Developer Environment Manager that sits on top of your Linux "
            "package manager and gives you one modern interface for installing, "
            "managing, updating, verifying and removing languages, compilers, "
            "SDKs and developer tools — no terminal required.")
        blurb.setObjectName("CardDesc")
        blurb.setWordWrap(True)
        self.add_body_widget(blurb)

        self.add_body_widget(section_label("TECH STACK"))
        stack = QLabel(
            "Python 3 · PySide6 (Qt) · SQLite · Requests · subprocess · "
            "threading · logging · pathlib · GitPython · PyInstaller")
        stack.setObjectName("CardDesc")
        stack.setWordWrap(True)
        self.add_body_widget(stack)

        self.add_body_widget(section_label("ENVIRONMENT"))
        try:
            dist = detect_distribution()
            env = (f"Detected distribution: {dist.display_name}  |  "
                   f"Package manager: {dist.package_manager.upper()}  |  "
                   f"{len(REGISTRY.all())} plugins loaded")
        except OSError as exc:
            env = str(exc)
        lbl = QLabel(env)
        lbl.setObjectName("CardMeta")
        self.add_body_widget(lbl)

        foot = QLabel(f"License: {__license__}\n"
                      "Built for the Linux developer community.")
        foot.setObjectName("CardMeta")
        foot.setAlignment(Qt.AlignCenter)
        self.add_body_widget(foot)

    def _wrap(self, layout) -> object:
        from PySide6.QtWidgets import QWidget
        w = QWidget()
        w.setLayout(layout)
        return w
