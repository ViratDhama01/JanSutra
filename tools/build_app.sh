#!/bin/bash
echo "Building JanSutra..."

# Ensure we are in the project root
cd "$(dirname "$0")/.."

# Clean previous builds
rm -rf build dist JanSutra.spec

# Build command
# --paths src/python: makes sure imports like 'from main import ...' work
# --add-data "src/assets:src/assets": copies assets folder
# --add-data "src/core:src/core": copies core folder (JS files)
# --add-data "src/ui:src/ui": copies ui folder (if needed for resources)
# --hidden-import PIL: ensures Pillow is included
# --hidden-import customtkinter: ensures ctk is included

pyinstaller --noconfirm --onedir --windowed --name "JanSutra" \
    --icon "src/assets/logo.icns" \
    --paths "src/python" \
    --add-data "src/assets:src/assets" \
    --add-data "src/core:src/core" \
    --add-data "src/ui:src/ui" \
    --hidden-import "PIL" \
    --hidden-import "customtkinter" \
    src/ui/app_ui.py

echo "Build complete. App located at dist/JanSutra.app"
