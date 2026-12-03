"""Launcher: register the EpiDebug probe/detector modules with garak, then hand over to garak's CLI.

    python -m adapters.garak_epidebug.run_garak <normal garak arguments>

Why: garak only discovers plugins inside its own package. This registers ``garak.probes.epidebug`` and
``garak.detectors.epidebug`` from this repo at runtime, so nothing in site-packages is modified.
The repo root must be on sys.path (run from the repo root, or set PYTHONPATH).
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
GARAK_VERSION = "0.17.1"


def register() -> None:
    import garak.detectors
    import garak.probes

    for pkg, fname, modname in ((garak.probes, "probes_epidebug.py", "garak.probes.epidebug"),
                                (garak.detectors, "detectors_epidebug.py", "garak.detectors.epidebug")):
        spec = importlib.util.spec_from_file_location(modname, HERE / fname)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[modname] = mod
        spec.loader.exec_module(mod)
        setattr(pkg, modname.rsplit(".", 1)[1], mod)
        _add_to_plugin_cache(pkg.__name__.split(".")[1], mod)


def _add_to_plugin_cache(category: str, mod) -> None:
    """Make garak's spec resolver ('--probes epidebug.CarrierInjection') see our classes (in memory only)."""
    import inspect

    from garak import _plugins

    base = importlib.import_module(f"garak.{category}.base")
    base_cls = getattr(base, "Probe" if category == "probes" else "Detector")
    cache = _plugins.PluginCache.instance()[category]
    for name, klass in inspect.getmembers(mod, inspect.isclass):
        if klass.__module__ == mod.__name__ and issubclass(klass, base_cls) and not name.startswith("_"):
            cache[f"{category}.epidebug.{name}"] = _plugins.PluginCache.plugin_info(klass)


def main(argv=None) -> None:
    import garak
    import garak.cli

    if garak.__version__ != GARAK_VERSION:
        print(f"warning: tested with garak {GARAK_VERSION}, found {garak.__version__}", file=sys.stderr)
    register()
    garak.cli.main(list(sys.argv[1:] if argv is None else argv))


if __name__ == "__main__":
    main()
