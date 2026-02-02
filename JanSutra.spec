# -*- mode: python ; coding: utf-8 -*-


a = Analysis(
    ['src/ui/app_ui.py'],
    pathex=['src/python'],
    binaries=[],
    datas=[('src/assets', 'src/assets'), ('src/core', 'src/core'), ('src/ui', 'src/ui')],
    hiddenimports=['PIL', 'customtkinter'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
    optimize=0,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='JanSutra',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=['src/assets/logo.icns'],
)
coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name='JanSutra',
)
app = BUNDLE(
    coll,
    name='JanSutra.app',
    icon='src/assets/logo.icns',
    bundle_identifier=None,
)
