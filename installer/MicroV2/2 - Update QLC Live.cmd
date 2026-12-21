@echo off
setlocal EnableExtensions DisableDelayedExpansion
set "PSModulePath=%SystemRoot%\System32\WindowsPowerShell\v1.0\Modules"
pushd "%~dp0" || exit /b 1
echo QLC Live Micro V2 - plugin update for the matching Windows x64 transfer kit
powershell.exe -NoProfile -Command "$ErrorActionPreference='Stop'; if(Get-Process qlcplus5 -ErrorAction SilentlyContinue){throw 'Close QLC+ before updating.'}; $roots=@(Get-ChildItem -LiteralPath (Join-Path $env:LOCALAPPDATA 'Programs') -Directory -Filter 'QLC Live*' | Where-Object { (Test-Path -LiteralPath (Join-Path $_.FullName 'Live\OutputRoute.qml')) -and (Test-Path -LiteralPath (Join-Path $_.FullName 'App\Plugins\soundswitch.dll')) }); if(!$roots.Count){throw 'No matching QLC Live kit with the output selector found under this Windows account.'}; $new='77A54170CDC243FF734D9CEBE20BF720745DBFF05809248AE3A1ED4C9110A691'; if((Get-FileHash -LiteralPath '.\soundswitch.dll').Hash -ne $new){throw 'Update file missing or damaged. Extract the complete ZIP.'}; foreach($r in $roots){$app=Join-Path $r.FullName 'App';$f=Join-Path $app 'Plugins\soundswitch.dll';if((Get-FileHash -LiteralPath (Join-Path $app 'qlcplus5.exe')).Hash -ne 'E97AC1410814E62A0E95D3588BB2AA138305CF75DEAC4F313000BF1810FD9B2B'){throw 'Unexpected QLC+ build'};$old=(Get-FileHash -LiteralPath $f).Hash;if($old -eq $new){Write-Host 'Already updated' $f;continue};if($old -ne 'FABAE52891225FE1902B29DC15F89F48C52121181B5D0710BF6EF9F34C1365DA'){throw 'Unknown plugin build. Kept the existing file.'};$temp=$f+'.'+[guid]::NewGuid()+'.tmp';$backup=Join-Path $r.FullName ('soundswitch-before-v2-'+[guid]::NewGuid()+'.bak');Copy-Item -LiteralPath '.\soundswitch.dll' -Destination $temp;if((Get-FileHash -LiteralPath $temp).Hash -ne $new){throw 'Copy verification failed'};[IO.File]::Replace($temp,$f,$backup);Write-Host 'Updated' $f;Write-Host 'Backup' $backup}"
if errorlevel 1 goto failed
echo Open QLC Live. Start with Blackout. Select Art-Net / DMX then SoundSwitch Micro.
echo V2 output is experimental. Verify on one known fixture before using it live.
pause
exit /b 0
:failed
echo Update not confirmed. See the error above.
pause
exit /b 1
