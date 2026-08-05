"""
Developer utility plugins: Git, Docker, Podman, QEMU, VirtualBox, VS Code,
Neovim, Emacs, tmux, SSH, curl, wget, tree, jq, ripgrep, fd and fzf.
"""

from kraken.config import CACHE_DIR
from kraken.core.runner import Command
from kraken.plugins.base import ToolPlugin, register


class GitPlugin(ToolPlugin):
    id = "git"
    name = "Git"
    description = "Distributed version control system."
    category = "tool"
    homepage = "https://git-scm.com"
    tags = ["vcs", "git", "version-control"]
    icon_name = "git"
    packages = {
        "apt": ["git", "git-lfs"],
        "dnf": ["git", "git-lfs"],
        "pacman": ["git", "git-lfs"],
        "zypper": ["git", "git-lfs"],
    }
    check = (["git"], "--version")


class DockerPlugin(ToolPlugin):
    id = "docker"
    name = "Docker"
    description = "Platform for developing, shipping and running containerized apps."
    category = "tool"
    homepage = "https://www.docker.com"
    tags = ["containers", "docker", "devops"]
    icon_name = "docker"
    packages = {
        "apt": ["docker.io"],
        "dnf": ["docker"],
        "pacman": ["docker"],
        "zypper": ["docker"],
    }
    check = (["docker"], "--version")
    post_install = [
        # Allow the current user to use Docker without sudo.
        Command(["sh", "-c", "usermod -aG docker ${SUDO_USER:-$USER}"],
                label="Add user to docker group", elevate=True),
    ]


class PodmanPlugin(ToolPlugin):
    id = "podman"
    name = "Podman"
    description = "Daemonless container engine, Docker-compatible."
    category = "tool"
    homepage = "https://podman.io"
    tags = ["containers", "podman"]
    icon_name = "podman"
    packages = {
        "apt": ["podman"],
        "dnf": ["podman"],
        "pacman": ["podman"],
        "zypper": ["podman"],
    }
    check = (["podman"], "--version")


class QemuPlugin(ToolPlugin):
    id = "qemu"
    name = "QEMU"
    description = "Open-source machine emulator and virtualizer."
    category = "tool"
    homepage = "https://www.qemu.org"
    tags = ["virtualization", "emulator", "qemu"]
    icon_name = "qemu"
    packages = {
        "apt": ["qemu-system-x86", "qemu-utils"],
        "dnf": ["qemu-system-x86"],
        "pacman": ["qemu-system-x86"],
        "zypper": ["qemu-x86", "qemu-tools"],
    }
    check = (["qemu-system-x86_64"], "--version")


class VirtualBoxPlugin(ToolPlugin):
    id = "virtualbox"
    name = "VirtualBox"
    description = "Powerful x86 and AMD64/Intel64 virtualization product."
    category = "tool"
    homepage = "https://www.virtualbox.org"
    tags = ["virtualization", "virtualbox"]
    icon_name = "virtualbox"
    packages = {
        "apt": ["virtualbox"],
        "dnf": ["VirtualBox"],
        "pacman": ["virtualbox"],
        "zypper": ["virtualbox"],
    }
    check = (["VBoxManage"], "--version")


class VSCodePlugin(ToolPlugin):
    id = "vscode"
    name = "Visual Studio Code"
    description = "Popular code editor by Microsoft."
    category = "tool"
    homepage = "https://code.visualstudio.com"
    tags = ["editor", "ide", "vscode"]
    icon_name = "vscode"
    packages = {}
    check = (["code"], "--version")

    def install_commands(self, family):
        from kraken.plugins.util import go_arch
        arch = "amd64" if go_arch() == "amd64" else "arm64"
        deb = CACHE_DIR / "code.deb"
        if family == "apt":
            return [
                Command(["curl", "-L", "--fail", "-o", str(deb),
                         f"https://code.visualstudio.com/sha/download?build=stable&os=linux-deb-{arch}"],
                        label="Download VS Code .deb"),
                Command(["dpkg", "-i", str(deb)], label="Install VS Code (dpkg)", elevate=True),
                Command(["apt-get", "install", "-f", "-y"], label="Fix dependencies",
                        elevate=True),
            ]
        raise ValueError(
            "VS Code auto-install currently supports Debian/Ubuntu-based systems. "
            "On other distros install 'code' via your package manager manually."
        )


class NeovimPlugin(ToolPlugin):
    id = "neovim"
    name = "Neovim"
    description = "Hyperextensible Vim-based text editor."
    category = "tool"
    homepage = "https://neovim.io"
    tags = ["editor", "vim", "neovim"]
    icon_name = "neovim"
    packages = {
        "apt": ["neovim"],
        "dnf": ["neovim"],
        "pacman": ["neovim"],
        "zypper": ["neovim"],
    }
    check = (["nvim"], "--version")


class EmacsPlugin(ToolPlugin):
    id = "emacs"
    name = "Emacs"
    description = "Extensible, self-documenting text editor and Lisp environment."
    category = "tool"
    homepage = "https://www.gnu.org/software/emacs/"
    tags = ["editor", "emacs", "lisp"]
    icon_name = "emacs"
    packages = {
        "apt": ["emacs-nox"],
        "dnf": ["emacs"],
        "pacman": ["emacs"],
        "zypper": ["emacs"],
    }
    check = (["emacs"], "--version")


class TmuxPlugin(ToolPlugin):
    id = "tmux"
    name = "tmux"
    description = "Terminal multiplexer for persistent sessions."
    category = "tool"
    homepage = "https://github.com/tmux/tmux"
    tags = ["terminal", "multiplexer", "tmux"]
    icon_name = "tmux"
    packages = {
        "apt": ["tmux"],
        "dnf": ["tmux"],
        "pacman": ["tmux"],
        "zypper": ["tmux"],
    }
    check = (["tmux"], "-V")


class SshPlugin(ToolPlugin):
    id = "ssh"
    name = "OpenSSH"
    description = "Secure Shell client and remote-access suite."
    category = "tool"
    homepage = "https://www.openssh.com"
    tags = ["ssh", "remote", "security"]
    icon_name = "ssh"
    packages = {
        "apt": ["openssh-client"],
        "dnf": ["openssh-clients"],
        "pacman": ["openssh"],
        "zypper": ["openssh"],
    }
    check = (["ssh"], "-V")


class CurlPlugin(ToolPlugin):
    id = "curl"
    name = "curl"
    description = "Command-line tool for transferring data with URLs."
    category = "tool"
    homepage = "https://curl.se"
    tags = ["network", "curl", "http"]
    icon_name = "curl"
    packages = {
        "apt": ["curl"],
        "dnf": ["curl"],
        "pacman": ["curl"],
        "zypper": ["curl"],
    }
    check = (["curl"], "--version")


class WgetPlugin(ToolPlugin):
    id = "wget"
    name = "wget"
    description = "Retrieves files using HTTP, HTTPS and FTP."
    category = "tool"
    homepage = "https://www.gnu.org/software/wget/"
    tags = ["network", "wget", "download"]
    icon_name = "wget"
    packages = {
        "apt": ["wget"],
        "dnf": ["wget"],
        "pacman": ["wget"],
        "zypper": ["wget"],
    }
    check = (["wget"], "--version")


class TreePlugin(ToolPlugin):
    id = "tree"
    name = "tree"
    description = "Displays directory trees in a friendly format."
    category = "tool"
    homepage = "https://oldmanprogrammer.net/source.php?dir=projects/tree"
    tags = ["cli", "tree", "files"]
    icon_name = "tree"
    packages = {
        "apt": ["tree"],
        "dnf": ["tree"],
        "pacman": ["tree"],
        "zypper": ["tree"],
    }
    check = (["tree"], "--version")


class JqPlugin(ToolPlugin):
    id = "jq"
    name = "jq"
    description = "Lightweight JSON processor for the command line."
    category = "tool"
    homepage = "https://jqlang.github.io/jq/"
    tags = ["cli", "json", "jq"]
    icon_name = "jq"
    packages = {
        "apt": ["jq"],
        "dnf": ["jq"],
        "pacman": ["jq"],
        "zypper": ["jq"],
    }
    check = (["jq"], "--version")


class RipgrepPlugin(ToolPlugin):
    id = "ripgrep"
    name = "ripgrep (rg)"
    description = "Ultra-fast recursive grep alternative."
    category = "tool"
    homepage = "https://github.com/BurntSushi/ripgrep"
    tags = ["cli", "search", "rg"]
    icon_name = "ripgrep"
    packages = {
        "apt": ["ripgrep"],
        "dnf": ["ripgrep"],
        "pacman": ["ripgrep"],
        "zypper": ["ripgrep"],
    }
    check = (["rg"], "--version")


class FdPlugin(ToolPlugin):
    id = "fd"
    name = "fd"
    description = "Simple, fast and user-friendly alternative to 'find'."
    category = "tool"
    homepage = "https://github.com/sharkdp/fd"
    tags = ["cli", "files", "find"]
    icon_name = "fd"
    packages = {
        "apt": ["fd-find"],
        "dnf": ["fd-find"],
        "pacman": ["fd"],
        "zypper": ["fd"],
    }
    check = (["fdfind"], "--version")


class FzfPlugin(ToolPlugin):
    id = "fzf"
    name = "fzf"
    description = "Command-line fuzzy finder."
    category = "tool"
    homepage = "https://github.com/junegunn/fzf"
    tags = ["cli", "fuzzy", "search"]
    icon_name = "fzf"
    packages = {
        "apt": ["fzf"],
        "dnf": ["fzf"],
        "pacman": ["fzf"],
        "zypper": ["fzf"],
    }
    check = (["fzf"], "--version")


for _p in (GitPlugin, DockerPlugin, PodmanPlugin, QemuPlugin, VirtualBoxPlugin,
           VSCodePlugin, NeovimPlugin, EmacsPlugin, TmuxPlugin, SshPlugin,
           CurlPlugin, WgetPlugin, TreePlugin, JqPlugin, RipgrepPlugin,
           FdPlugin, FzfPlugin):
    register(_p())
