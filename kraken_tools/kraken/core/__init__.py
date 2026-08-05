"""
Kraken core — the application model layer.

Contains everything that does not depend on the Qt user interface:

    * :mod:`kraken.core.logger`    – central logging
    * :mod:`kraken.core.distro`    – Linux distribution detection
    * :mod:`kraken.core.pkgmanager`– package-manager abstraction
    * :mod:`kraken.core.runner`    – safe subprocess execution
    * :mod:`kraken.core.security`  – privilege elevation + command policy
    * :mod:`kraken.core.database`  – SQLite persistence
    * :mod:`kraken.core.installer` – the installation/management engine
"""
