!include "MUI2.nsh"

!define APP_NAME "CCTV Server"
!define APP_EXE "CCTVServer.exe"
!define APP_DIR "$PROGRAMFILES\CCTVServer"
!define INSTALLER_NAME "CCTVServerInstaller.exe"

Name "${APP_NAME}"
OutFile "${INSTALLER_NAME}"
InstallDir "${APP_DIR}"
RequestExecutionLevel admin

!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_LANGUAGE "English"

Section "Install"
  SetOutPath "$INSTDIR"
  File "..\dist\${APP_EXE}"

  CreateDirectory "$SMPROGRAMS\CCTV Server"
  CreateShortcut "$SMPROGRAMS\CCTV Server\CCTV Server.lnk" "$INSTDIR\${APP_EXE}"
  CreateShortcut "$DESKTOP\CCTV Server.lnk" "$INSTDIR\${APP_EXE}"

  WriteUninstaller "$INSTDIR\Uninstall.exe"
SectionEnd

Section "Uninstall"
  Delete "$INSTDIR\${APP_EXE}"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"

  Delete "$SMPROGRAMS\CCTV Server\CCTV Server.lnk"
  RMDir "$SMPROGRAMS\CCTV Server"
  Delete "$DESKTOP\CCTV Server.lnk"
SectionEnd
