a = Analysis(['main.py'], pathex=[], binaries=[], datas=[('Manual_RU.md','.'),('Manual_EN.md','.'),('DungeonTable.ico','.'),('DungeonTable.png','.')],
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
exe = EXE(pyz, a.scripts, [], exclude_binaries=True, name='DungeonTable', debug=False, strip=False, upx=False, console=False, icon="DungeonTable.ico")
coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='DungeonTable')
