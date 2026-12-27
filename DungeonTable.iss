[Setup]
AppId=DungeonTable.AmberTools
AppName=Dungeon Table
AppVersion=1.3.0
DefaultDirName={localappdata}\Programs\DungeonTable
DefaultGroupName=Dungeon Table
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=installer
OutputBaseFilename=DungeonTable-Setup-x64
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
SetupIconFile=src\resources\DungeonTable.ico
UninstallDisplayIcon={app}\DungeonTable.exe
[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; Flags: unchecked
[Files]
Source: "dist\DungeonTable\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "examples\Demo.dndparty"; DestDir: "{app}"; Flags: ignoreversion
Source: "docs\Manual_*.md"; DestDir: "{app}"; Flags: ignoreversion
Source: "docs\LGPL-3"; DestDir: "{app}"; Flags: ignoreversion
Source: "docs\GPL-3"; DestDir: "{app}"; Flags: ignoreversion
[Icons]
Name: "{group}\Dungeon Table"; Filename: "{app}\DungeonTable.exe"; IconFilename: "{app}\DungeonTable.exe"
Name: "{autodesktop}\Dungeon Table"; Filename: "{app}\DungeonTable.exe"; IconFilename: "{app}\DungeonTable.exe"; Tasks: desktopicon
[Run]
Filename: "{app}\DungeonTable.exe"; Description: "{cm:LaunchProgram,Dungeon Table}"; Flags: nowait postinstall skipifsilent
