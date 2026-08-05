"""
Kraken Tools — The Ultimate Linux Developer Environment Manager.

A production-oriented desktop application for Linux that lets developers
install, manage, update, verify and remove programming languages, SDKs,
compilers, package managers and development tools through a modern
graphical interface.

This package contains the application core, the plugin system, the
templates and the Qt user interface. It is built with the MVC pattern:

    * Model   : :mod:`kraken.core` and :mod:`kraken.plugins`
    * View    : :mod:`kraken.ui`
    * Control : :mod:`kraken.core.installer` (the engine)
"""

__version__ = "1.0.0"
__app_name__ = "Kraken Tools"
__tagline__ = "The Ultimate Linux Developer Environment Manager"
__authors__ = ["Kraken Tools Contributors"]
__license__ = "GPL-3.0-or-later"
