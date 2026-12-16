; Inno Setup script for Fintr Deck (per-user install, no admin required).
; Build: powershell -ExecutionPolicy Bypass -File build_installer.ps1
; File is saved as UTF-8 with BOM (Inno Setup 6 Unicode).

#define AppName "Fintr Deck"
#ifndef AppVersion
  #define AppVersion "1.6.0"
#endif
#ifndef AppVersion4
  #define AppVersion4 "1.6.0.0"
#endif

[Setup]
AppId={{7F3A6E2C-5B1D-4C8E-9A64-2D8E1F0B7C35}
AppName={#AppName}
AppVersion={#AppVersion}
AppVerName={#AppName} {#AppVersion}
AppPublisher=Fintr Deck
AppPublisherURL=https://github.com/mariankopcil3-netizen/fintr-deck
AppSupportURL=https://github.com/mariankopcil3-netizen/fintr-deck/issues
AppUpdatesURL=https://github.com/mariankopcil3-netizen/fintr-deck/releases/latest
VersionInfoVersion={#AppVersion4}
VersionInfoProductName={#AppName}
VersionInfoDescription={#AppName} Setup
DefaultDirName={localappdata}\Programs\FintrDeck
DefaultGroupName={#AppName}
DisableProgramGroupPage=yes
DisableStartupPrompt=yes
LicenseFile=..\LICENSE
InfoBeforeFile=..\docs\START_HERE.txt
OutputDir=..\dist
OutputBaseFilename=FintrDeck-Setup-{#AppVersion}
SetupIconFile=..\pc_app\assets\app_icon.ico
UninstallDisplayIcon={app}\FintrDeck.exe
UninstallDisplayName={#AppName} {#AppVersion}
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
RestartApplications=no
ShowLanguageDialog=no

[Languages]
Name: "czech"; MessagesFile: "compiler:Languages\Czech.isl"

[Tasks]
Name: "desktopicon"; Description: "Vytvořit zástupce na ploše"; GroupDescription: "Zástupci:"
Name: "autostart"; Description: "Spouštět Fintr Deck po přihlášení"; GroupDescription: "Start: "; Flags: unchecked

[Files]
Source: "..\build\release\FintrDeck\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\FintrDeck.exe"; WorkingDir: "{app}"; IconFilename: "{app}\FintrDeck.exe"
Name: "{group}\Flash firmware (ESP32)"; Filename: "{app}\flash_firmware.bat"; WorkingDir: "{app}"; IconFilename: "{app}\FintrDeck.exe"
Name: "{group}\Quick start (START_HERE)"; Filename: "{app}\START_HERE.txt"
Name: "{group}\Zapojení (wiring.svg)"; Filename: "{app}\wiring.svg"
Name: "{group}\Odinstalovat {#AppName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\FintrDeck.exe"; WorkingDir: "{app}"; IconFilename: "{app}\FintrDeck.exe"; Tasks: desktopicon
Name: "{userstartup}\{#AppName}"; Filename: "{app}\FintrDeck.exe"; WorkingDir: "{app}"; IconFilename: "{app}\FintrDeck.exe"; Tasks: autostart

[Run]
Filename: "{app}\FintrDeck.exe"; Description: "Spustit {#AppName}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
Type: files; Name: "{app}\_internal\assets\wallpapers\*.bin"
