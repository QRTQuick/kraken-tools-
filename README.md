# 🐙 Kraken Tools

> **The Ultimate Linux Developer Environment Manager.**

Kraken Tools is a **production-oriented, open-source desktop application** for Linux that lets developers **install, manage, update, verify and remove** programming languages, SDKs, compilers, package managers and development tools through a modern graphical interface — **no terminal commands required.**

It is **not** an IDE and **not** a package manager. It is a *Developer Environment Manager* that sits on top of your Linux package manager and gives you one interface for everything you need to set up a complete development environment.

---

## ✨ Features

- **Language installer** — one-click install for Python, Rust, Go, Node.js, Java, C, C++, Zig, Lua, PHP, Ruby, Perl, Swift, Kotlin and more.
- **Compiler manager** — GCC, Clang, LLVM, GDB, Make, CMake, Meson, Ninja, NASM, YASM.
- **SDKs & build tools** — Cargo, npm, pnpm, Yarn, Maven, Gradle, pip, Poetry, uv, Composer.
- **Developer utilities** — Git, Docker, Podman, QEMU, VirtualBox, VS Code, Neovim, Emacs, tmux, SSH, curl, wget, tree, jq, ripgrep, fd, fzf.
- **Automatic distribution detection** — Ubuntu, Debian, Mint, Pop!_OS, Elementary, Kali, Fedora, Rocky, AlmaLinux, Arch, Manjaro, openSUSE, and other Ubuntu-based distros. Chooses `apt` / `dnf` / `pacman` / `zypper` automatically.
- **Automatic setup** — configures `PATH`, verifies the install, shows the version, detects broken tools and offers repair.
- **Health dashboard** — installed languages/tools, broken tools, disk usage, compiler versions, package-manager status, environment variables.
- **Project templates** — one-click scaffolds for Python, Rust, Node, Java, C, C++, Qt and GTK projects.
- **Instant fuzzy search** across languages, tools, SDKs, templates and pages.
- **Plugin architecture** — every tool is a plugin. Add a new language by dropping in a plugin module.
- **Security first** — allow-listed commands, confirmation before privileged operations, and a full audit log of every installation.
- **MVC architecture**, modular codebase, fully documented, type-hinted, PEP 8.

---

## 🚀 Quick start

### From source

```bash
# 1. Install dependencies
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 2. Run Kraken Tools
python -m kraken
```

### Build a standalone binary

```bash
pip install pyinstaller
pyinstaller build/kraken.spec
# output: dist/KrakenTools/KrakenTools
```

### Command-line

```bash
python -m kraken --version   # print version
python -m kraken --health    # print a text health report
python -m kraken             # launch the GUI
```

---

## 🧰 Supported platforms

| Distribution family | Package manager |
|---------------------|-----------------|
| Ubuntu, Debian, Mint, Pop!_OS, Elementary, Kali, Raspberry Pi OS, other `.deb` | `apt` |
| Fedora, Rocky, AlmaLinux, RHEL, CentOS | `dnf` |
| Arch, Manjaro, EndeavourOS | `pacman` |
| openSUSE Leap / Tumbleweed | `zypper` |

Privileged operations use **`pkexec`** (Polkit) by default and fall back to `sudo`. Override with the `KRAKEN_SUDO` environment variable.

---

## 🧩 How the plugin system works

Each tool lives in a plugin module under `kraken/plugins/`. A plugin declares its
metadata, the native packages for each package-manager family, optional custom
install steps, and a verify command. Adding a new tool is a new file:

```python
# kraken/plugins/mytool.py
from kraken.plugins.base import ToolPlugin, register

class MyToolPlugin(ToolPlugin):
    id = "mytool"
    name = "My Tool"
    description = "Does amazing things."
    category = "tool"
    packages = {"apt": ["mytool"], "dnf": ["mytool"], "pacman": ["mytool"]}
    check = (["mytool"], "--version")

register(MyToolPlugin())
```

Drop user plugins into the user plugin directory
(`~/.local/share/kraken/plugins/`) and restart — no core changes required.

---

## 🔒 Security model

- A **command allow-list** (`kraken/core/security.py`) means a plugin cannot execute arbitrary binaries.
- No shell pipelines are used (`subprocess` with explicit argv), so there is no shell injection surface.
- Privileged operations are **confirmed** in the UI and run through `pkexec`/`sudo`.
- Every installation is written to an **audit log** (`~/.local/share/kraken/logs/kraken.log`) and a SQLite activity log shown in the **Logs** page.

---

## 🏗 Architecture

```
kraken/
├── main.py            # CLI entry point
├── app.py             # QApplication bootstrap + theme
├── config.py          # runtime paths / settings
├── core/              # MODEL + CONTROLLER (Qt-free)
│   ├── distro.py      # distribution detection
│   ├── pkgmanager.py  # apt / dnf / pacman / zypper abstraction
│   ├── runner.py      # safe subprocess execution
│   ├── security.py    # allow-list + privilege elevation
│   ├── database.py    # SQLite persistence
│   ├── installer.py   # installation/management engine
│   ├── health.py      # dashboard metrics
│   └── pluginhub.py   # plugin discovery
├── plugins/           # every language/compiler/SDK/tool plugin
├── templates/         # project scaffolders
└── ui/                # VIEW (PySide6)
    ├── theme.py       # neon glassmorphism stylesheet
    ├── icons.py       # SVG octopus + tool icons
    ├── bus.py         # Qt event bus / controller glue
    ├── mainwindow.py  # sidebar shell
    ├── widgets.py     # cards, toasts, stat cards
    └── pages/         # dashboard, catalog, templates, settings, …
tests/                 # unittest suite (headless, CI-friendly)
```

MVC mapping: **Model** = `core` + `plugins` + `templates`, **View** = `ui`,
**Controller** = `core/installer.py` + `ui/bus.py`.

---

## 🧪 Tests

```bash
python -m unittest discover -s tests -t .
```

The suite covers the security allow-list, package-manager command generation,
plugin discovery & command allow-listing, version parsing, database round-trips,
template scaffolding and a full headless UI smoke test (skipped gracefully where
Qt cannot initialise).

---

## 📦 Data & configuration

- Data dir: `~/.local/share/kraken/` (override with `KRAKEN_HOME`)
- Log file: `~/.local/share/kraken/logs/kraken.log`
- Database: `~/.local/share/kraken/data/kraken.db`
- User plugins: `~/.local/share/kraken/plugins/`

---

## 🗺 Roadmap (future)

- Cloud sync & plugin marketplace
- Container templates
- AI assistant (optional)
- Remote machine management
- Workspace backup & environment export/import
- Multiple compiler versions & cross-compilation
- Offline package cache

---

## ⚖️ License

GPL-3.0-or-later. Built for the Linux developer community.
