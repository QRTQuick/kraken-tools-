"""Concrete project template definitions."""

from kraken.templates.base import ProjectTemplate, register_template


register_template(ProjectTemplate(
    id="python",
    name="Python Project",
    description="Standard Python package layout with pyproject.toml and venv docs.",
    language="Python",
    icon_name="python",
    tags=["python", "package"],
    files={
        "pyproject.toml": '[project]\n'
                           'name = "myproject"\n'
                           'version = "0.1.0"\n'
                           'requires-python = ">=3.10"\n'
                           '\n'
                           '[tool.pytest.ini_options]\n'
                           'testpaths = ["tests"]\n',
        "myproject/__init__.py": '"""My Python project."""\n\n'
                                 'VERSION = "0.1.0"\n',
        "main.py": 'def main() -> None:\n'
                   '    print("Hello from Kraken Python project!")\n'
                   '\n\n'
                   'if __name__ == "__main__":\n'
                   '    main()\n',
        "tests/test_sample.py": 'def test_smoke():\n'
                                '    assert True\n',
        "README.md": "# My Python Project\n\n"
                     "Created with **Kraken Tools**.\n",
        ".gitignore": "__pycache__/\n*.py[cod]\n.venv/\ndist/\nbuild/\n",
    },
))

register_template(ProjectTemplate(
    id="rust",
    name="Rust Project",
    description="Cargo binary crate scaffold.",
    language="Rust",
    icon_name="rust",
    tags=["rust", "cargo", "binary"],
    files={
        "Cargo.toml": '[package]\n'
                      'name = "myproject"\n'
                      'version = "0.1.0"\n'
                      'edition = "2021"\n'
                      '\n'
                      '[dependencies]\n',
        "src/main.rs": 'fn main() {\n'
                       '    println!("Hello from Kraken Rust project!");\n'
                       '}\n',
        "README.md": "# My Rust Project\n\nCreated with **Kraken Tools**.\n",
        ".gitignore": "/target\n",
    },
))

register_template(ProjectTemplate(
    id="node",
    name="Node.js Project",
    description="npm JavaScript project with ES modules and tests.",
    language="JavaScript",
    icon_name="node",
    tags=["node", "js", "npm"],
    files={
        "package.json": '{\n'
                        '  "name": "myproject",\n'
                        '  "version": "1.0.0",\n'
                        '  "type": "module",\n'
                        '  "scripts": {\n'
                        '    "start": "node src/index.js",\n'
                        '    "test": "node --test"\n'
                        '  }\n'
                        '}\n',
        "src/index.js": 'console.log("Hello from Kraken Node project!");\n',
        "test/app.test.js": 'import test from "node:test";\n'
                            'import assert from "node:assert/strict";\n'
                            'test("smoke", () => assert.ok(true));\n',
        "README.md": "# My Node Project\n\nCreated with **Kraken Tools**.\n",
        ".gitignore": "node_modules/\n",
    },
))

register_template(ProjectTemplate(
    id="java",
    name="Java Project",
    description="Plain Java app with a Makefile-based build (no heavy build tool).",
    language="Java",
    icon_name="java",
    tags=["java", "jvm"],
    files={
        "src/com/example/App.java": 'package com.example;\n\n'
                                    'public class App {\n'
                                    '    public static void main(String[] args) {\n'
                                    '        System.out.println("Hello from Kraken Java!");\n'
                                    '    }\n'
                                    '}\n',
        "Makefile": '.PHONY: all run clean\n'
                    'all:\n\tjavac -d out src/com/example/App.java\n\n'
                    'run: all\n\tjava -cp out com.example.App\n\n'
                    'clean:\n\trm -rf out\n',
        "README.md": "# My Java Project\n\nCreated with **Kraken Tools**.\n",
        ".gitignore": "out/\n*.class\n",
    },
))

register_template(ProjectTemplate(
    id="c",
    name="C Project",
    description="Small C program with a Makefile.",
    language="C",
    icon_name="c",
    tags=["c", "make"],
    files={
        "main.c": '#include <stdio.h>\n\n'
                  'int main(void) {\n'
                  '    printf("Hello from Kraken C project!\\n");\n'
                  '    return 0;\n'
                  '}\n',
        "Makefile": 'CC ?= gcc\n'
                    'CFLAGS ?= -O2 -Wall -Wextra\n\n'
                    'all: app\n\n'
                    'app: main.c\n\t$(CC) $(CFLAGS) -o app main.c\n\n'
                    'clean:\n\trm -f app\n',
        "README.md": "# My C Project\n\nCreated with **Kraken Tools**.\n",
        ".gitignore": "app\n*.o\n",
    },
))

register_template(ProjectTemplate(
    id="cpp",
    name="C++ Project",
    description="C++20 program compiled with CMake.",
    language="C++",
    icon_name="cpp",
    tags=["c++", "cmake"],
    files={
        "CMakeLists.txt": 'cmake_minimum_required(VERSION 3.16)\n'
                          'project(myproject CXX)\n'
                          'set(CMAKE_CXX_STANDARD 20)\n'
                          'add_executable(app main.cpp)\n',
        "main.cpp": '#include <iostream>\n\n'
                    'int main() {\n'
                    '    std::cout << "Hello from Kraken C++ project!\\n";\n'
                    '    return 0;\n'
                    '}\n',
        "README.md": "# My C++ Project\n\n"
                     "```\nmkdir build && cd build && cmake .. && make\n```\n",
        ".gitignore": "build/\n",
    },
))

register_template(ProjectTemplate(
    id="qt",
    name="Qt Project",
    description="Qt6 Widgets application scaffold.",
    language="C++",
    icon_name="qt",
    tags=["c++", "qt", "gui"],
    files={
        "CMakeLists.txt": 'cmake_minimum_required(VERSION 3.16)\n'
                          'project(qtapp)\n'
                          'find_package(Qt6 REQUIRED COMPONENTS Widgets)\n'
                          'qt_standard_project_setup()\n'
                          'qt_add_executable(qtapp main.cpp)\n'
                          'target_link_libraries(qtapp PRIVATE Qt6::Widgets)\n',
        "main.cpp": '#include <QApplication>\n'
                    '#include <QLabel>\n\n'
                    'int main(int argc, char *argv[]) {\n'
                    '    QApplication app(argc, argv);\n'
                    '    QLabel label("Hello from Kraken Qt project!");\n'
                    '    label.show();\n'
                    '    return app.exec();\n'
                    '}\n',
        "README.md": "# My Qt Project\n\nCreated with **Kraken Tools**.\n",
        ".gitignore": "build/\n",
    },
))

register_template(ProjectTemplate(
    id="gtk",
    name="GTK Project",
    description="GTK4 C application scaffold.",
    language="C",
    icon_name="gtk",
    tags=["c", "gtk", "gui"],
    files={
        "main.c": '#include <gtk/gtk.h>\n\n'
                  'static void activate(GtkApplication *app, gpointer data) {\n'
                  '    (void)data;\n'
                  '    GtkWidget *win = gtk_application_window_new(app);\n'
                  '    gtk_window_set_title(GTK_WINDOW(win), "Kraken GTK");\n'
                  '    gtk_window_set_default_size(GTK_WINDOW(win), 400, 200);\n'
                  '    GtkWidget *label = gtk_label_new("Hello from Kraken GTK!");\n'
                  '    gtk_window_set_child(GTK_WINDOW(win), label);\n'
                  '    gtk_window_present(GTK_WINDOW(win));\n'
                  '}\n\n'
                  'int main(int argc, char **argv) {\n'
                  '    GtkApplication *app = gtk_application_new(\n'
                  '        "com.example.ktapp", G_APPLICATION_DEFAULT_FLAGS);\n'
                  '    g_signal_connect(app, "activate", G_CALLBACK(activate), NULL);\n'
                  '    int status = g_application_run(G_APPLICATION(app), argc, argv);\n'
                  '    g_object_unref(app);\n'
                  '    return status;\n'
                  '}\n',
        "meson.build": "project('ktapp', 'c')\n"
                       "gtkdep = dependency('gtk4')\n"
                       "executable('ktapp', 'main.c', dependencies: gtkdep)\n",
        "README.md": "# My GTK Project\n\n"
                     "```\nmeson setup build && ninja -C build\n```\n",
        ".gitignore": "build/\n",
    },
))
