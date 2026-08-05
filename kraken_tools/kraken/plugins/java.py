"""Java (OpenJDK) language plugin."""

from kraken.plugins.base import ToolPlugin, register


class JavaPlugin(ToolPlugin):
    id = "java"
    name = "Java (OpenJDK)"
    description = "Object-oriented, platform-independent language with the JVM."
    category = "language"
    homepage = "https://openjdk.org"
    tags = ["java", "jdk", "jvm", "openjdk"]
    icon_name = "java"
    packages = {
        "apt": ["openjdk-21-jdk"],
        "dnf": ["java-21-openjdk-devel"],
        "pacman": ["jdk-openjdk"],
        "zypper": ["java-21-openjdk-devel"],
    }
    check = (["java"], "-version")


register(JavaPlugin())
