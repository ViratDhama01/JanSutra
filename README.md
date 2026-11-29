# JanSutra

A Python desktop application. The interface entry point is [src/ui/app_ui.py](src/ui/app_ui.py), and [requirements.txt](requirements.txt) lists Python dependencies.

[JanSutra.spec](JanSutra.spec) defines the PyInstaller build. It packages the UI, core modules, and assets under `src/`. Run packaging commands from the repository root so the spec’s relative paths resolve.
