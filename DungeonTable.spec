a = Analysis(['src/__main__.py'], pathex=[SPECPATH], binaries=[], datas=[
    ('docs/Manual_*.md', 'docs'),
    ('src/resources/DungeonTable.ico', 'src/resources'),
    ('src/resources/DungeonTable.png', 'src/resources'),
],
    hiddenimports=[
    '__future__',
    'shiboken6',
    'shiboken6.Shiboken',
    'PySide6',
    'PySide6.QtCore',
    'PySide6.QtGui',
    'PySide6.QtWidgets',
], hookspath=[], runtime_hooks=[], excludes=[], noarchive=False)
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='DungeonTable', debug=False, strip=False, upx=False, console=False, icon="src/resources/DungeonTable.ico")
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='DungeonTable')
