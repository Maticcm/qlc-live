@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "PSModulePath=%SystemRoot%\System32\WindowsPowerShell\v1.0\Modules"
echo SoundSwitch Micro V2 - Windows driver repair for USB 15E4:005A only
echo Keep the Micro connected. Close SoundSwitch and QLC Live.
powershell.exe -NoProfile -Command "$d=@(Get-CimInstance Win32_PnPEntity | Where-Object DeviceID -like 'USB\VID_15E4&PID_005A*'); if($d.Count -ne 1 -or $d[0].Present -eq $false){Write-Host 'Connect exactly one Micro V2.';exit 1}; $d[0] | Format-List Name,ConfigManagerErrorCode,Service; if([int]$d[0].ConfigManagerErrorCode -eq 0 -and $d[0].Service -eq 'WinUSB'){exit 10}; if([int]$d[0].ConfigManagerErrorCode -ne 28){Write-Host 'This tool only handles Code 28. No driver changes made.';exit 1}; if(-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){Write-Host 'Right-click this file and choose Run as administrator.';exit 1}; exit 0"
if "%errorlevel%"=="10" goto good
if not "%errorlevel%"=="0" goto failed
set "SS=%ProgramFiles%\SoundSwitch\SSUSB"
if not exist "%SS%\zadic64.exe" set "SS=%ProgramFiles(x86)%\SoundSwitch\SSUSB"
if not exist "%SS%\zadic64.exe" goto missing
set "job=%ProgramFiles%\SoundSwitch-V2-Repair-%RANDOM%-%RANDOM%"
mkdir "%job%" || goto failed
pushd "%job%" || goto failed
copy /b "%SS%\zadic64.exe" ".\zadic64.exe" >nul || goto missing
copy /b "%SS%\DPInst64.exe" ".\DPInst64.exe" >nul || goto missing
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; if((Get-FileHash .\zadic64.exe).Hash -ne 'E452002B7187EDADBB197FCD21B945A81486B46CD6989AC98C303FBB996AD1E4' -or (Get-FileHash .\DPInst64.exe).Hash -ne '1947D97E34EC1CBFAD17477FD5CF6BCF32926BE8DAC2B76DA2F33F690CD76D5B'){exit 1}"
if not "%errorlevel%"=="0" goto missing
echo Generating a fresh V2 driver using the SoundSwitch tools...
.\zadic64.exe --vid 0x15e4 --pid 0x005A --create "SoundSwitch DMX Micro V2"
if not exist ".\usb_driver\libusb_device.inf" goto failed
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; $p=Get-Content -LiteralPath '.\usb_driver\libusb_device.inf' -Raw; if($p -notmatch 'VID_15E4&PID_005A' -or $p -notmatch 'WinUSB'){exit 1}"
if not "%errorlevel%"=="0" goto failed
echo Installing the V2 package...
.\DPInst64.exe /q /path "usb_driver"
%SystemRoot%\System32\pnputil.exe /scan-devices
powershell.exe -NoProfile -Command "for($n=0;$n -lt 10;$n++){Start-Sleep -Seconds 1;$d=Get-CimInstance Win32_PnPEntity | Where-Object DeviceID -like 'USB\VID_15E4&PID_005A*'; if($d -and $d.Present -ne $false -and [int]$d.ConfigManagerErrorCode -eq 0 -and $d.Service -eq 'WinUSB'){$d | Format-List Name,ConfigManagerErrorCode,Service;exit 0}}; $d | Format-List Name,ConfigManagerErrorCode,Service;exit 1"
if errorlevel 1 goto diagnose
:good
echo Windows reports the V2 is using WinUSB. Next run 2 - Update QLC Live.cmd as the normal show user.
pause
exit /b 0
:diagnose
echo Driver not confirmed. Windows driver diagnostics follow.
%SystemRoot%\System32\pnputil.exe /enum-devices /deviceid "USB\VID_15E4&PID_005A" /drivers
echo Try unplugging and reconnecting the Micro, then run this check again.
goto failed
:missing
echo Expected the original SSUSB tools from SoundSwitch 2.11.2 under Program Files\SoundSwitch.
echo Reinstall the official package or check its version. No unverified helper was run.
:failed
if defined job echo Repair folder: %job%
echo Stopped. Please keep this result for troubleshooting.
pause
exit /b 1
