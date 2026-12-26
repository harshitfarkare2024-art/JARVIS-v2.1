[Setup]
AppName=J.A.R.V.I.S.
AppVersion=2.1.0
AppPublisher=ClickLytics
VersionInfoVersion=2.1.0.0
VersionInfoProductVersion=2.1.0
VersionInfoProductName=J.A.R.V.I.S.
DefaultDirName={localappdata}\Programs\JARVIS
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
OutputDir=release
OutputBaseFilename=JARVIS-Setup
[Files]
Source: "dist\JARVIS\*"; DestDir: "{app}"; Flags: recursesubdirs
[Tasks]
Name: desktop; Description: "Create a desktop shortcut"
[Icons]
Name: "{autoprograms}\JARVIS"; Filename: "{app}\JARVIS.exe"
Name: "{autodesktop}\JARVIS"; Filename: "{app}\JARVIS.exe"; Tasks: desktop
[Run]
Filename: "{app}\JARVIS.exe"; Description: "Launch JARVIS"; Flags: nowait postinstall skipifsilent
