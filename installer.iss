#define MyAppName "Costa Brava Management"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "Costa Brava Management"
[Setup]
AppId={{B1A6C2C0-7A61-4B8D-8E30-7A2C0B4D1A91}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
DefaultDirName={autopf}\Costa Brava Management
DefaultGroupName=Costa Brava Management
OutputDir=dist\installer
OutputBaseFilename=CostaBravaManagement_Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
ArchitecturesInstallIn64BitMode=x64
UninstallDisplayIcon={app}\CostaBravaManagement.exe
[Files]
Source: "dist\CostaBravaManagement\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\Costa Brava Management"; Filename: "{app}\CostaBravaManagement.exe"
Name: "{autodesktop}\Costa Brava Management"; Filename: "{app}\CostaBravaManagement.exe"; Tasks: desktopicon
[Tasks]
Name: "desktopicon"; Description: "Crear acceso directo en el escritorio"; GroupDescription: "Accesos directos:"
[Run]
Filename: "{app}\CostaBravaManagement.exe"; Description: "Abrir Costa Brava Management"; Flags: postinstall nowait skipifsilent
