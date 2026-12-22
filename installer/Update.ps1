# Per-user installer and updater. Standalone updates need only this script.
param([string]$Root, [string]$Package, [switch]$InstallIfMissing, [string]$TestRoot)
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$digest = 'DDCEA9A1FD4CEC964C9AA3DBE5A090FA2FA01989E54045A3F53002E4C8040AF7'
if(![Environment]::Is64BitProcess){throw 'Use 64-bit Windows PowerShell or Install or Update.cmd.'}
if($Root -and $TestRoot){throw 'Use one target only.'}
$explicit=[bool]$Root
if($TestRoot){
    $Root=[IO.Path]::GetFullPath($TestRoot)
    if((Test-Path -LiteralPath $Root) -and !(Test-Path -LiteralPath "$Root\TestPlugins")){
        throw 'TestRoot must be new or an isolated test installation.'
    }
}
if(!$Root){
    $link=Join-Path ([Environment]::GetFolderPath('DesktopDirectory')) 'QLC Live.lnk'
    if(Test-Path -LiteralPath $link){
        $target=(New-Object -ComObject WScript.Shell).CreateShortcut($link).TargetPath
        if($target -and (Split-Path $target -Leaf) -eq 'Start Live.cmd' -and (Test-Path -LiteralPath $target)){
            $candidate=Split-Path $target
            if(Test-Path -LiteralPath "$candidate\App\qlcplus5.exe"){$Root=$candidate}
        }
    }
    if(!$Root){
        $programs=Join-Path $env:LOCALAPPDATA 'Programs'
        $found=@(Get-ChildItem -LiteralPath $programs -Directory -Filter 'QLC Live*' -ErrorAction SilentlyContinue |
            Where-Object {Test-Path -LiteralPath "$($_.FullName)\.kit-version"})
        if($found.Count -gt 1){throw 'Multiple installations found. Use Update.ps1 -Root with the desired folder.'}
        $Root=if($found.Count){$found[0].FullName}else{Join-Path $programs 'QLC Live'}
    }
}
$fresh=!(Test-Path -LiteralPath $Root)
$testInstall=$TestRoot -or (Test-Path -LiteralPath "$Root\TestPlugins")
if(Get-Process -Name qlcplus5 -ErrorAction SilentlyContinue){throw 'Close QLC+ before setup.'}
if(Get-NetTCPConnection -State Listen -LocalPort 18490,18494,18495 -ErrorAction SilentlyContinue){throw 'Close the running Live engine before setup.'}
if(!$testInstall -and (Get-Process -Name StreamDeck -ErrorAction SilentlyContinue)){
    throw 'Exit Stream Deck in the system tray and rerun setup. No files have been changed.'
}
if($fresh){
    if(!$InstallIfMissing -or $explicit){throw "No installation at $Root. Run Install or Update.cmd in the full private kit."}
    foreach($part in 'Setup.ps1','Packages\Lighting.zip','Packages\StreamDeck.msi','Packages\VC_redist.x64.exe'){
        if(!(Test-Path -LiteralPath (Join-Path $PSScriptRoot $part) -PathType Leaf)){
            throw "New PC setup requires $part from the full private kit. A GitHub checkout excludes private media."
        }
    }
    Write-Host "New installation at $Root"
    $options=@{}
    if($TestRoot){$options.TestRoot=$Root}
    & "$PSScriptRoot\Setup.ps1" @options
    if($LASTEXITCODE){throw 'Setup failed. Check the first error above.'}
}else{Write-Host "Updating existing installation at $Root"}
$Root=(Resolve-Path -LiteralPath $Root).Path
$py=Join-Path $Root 'runtime\Scripts\python.exe'
foreach($item in @($py,"$Root\Live\physical.json","$Root\Live\Live.qxw","$Root\App\Plugins\soundswitch.dll","$Root\QLC DJ\local_qlc.py")){
    if(!(Test-Path -LiteralPath $item -PathType Leaf)){throw "Missing $item. Use the complete school installation before applying this update."}
}
if((Get-FileHash -LiteralPath "$Root\App\qlcplus5.exe").Hash -ne 'E97AC1410814E62A0E95D3588BB2AA138305CF75DEAC4F313000BF1810FD9B2B'){throw 'Expected the QLC Live 5.3.0 Windows x64 build.'}
$deckRoot=if($testInstall){"$Root\TestPlugins"}else{Join-Path $env:APPDATA 'Elgato\StreamDeck\Plugins'}
$pluginName='local.qlc.livexl.sdPlugin'
$deck=Join-Path $deckRoot $pluginName
if(!$testInstall -and !(Test-Path -LiteralPath "$env:ProgramFiles\Elgato\StreamDeck\StreamDeck.exe")){
    $msi=Join-Path $PSScriptRoot 'Packages\StreamDeck.msi'
    if(!$fresh -and $InstallIfMissing -and (Test-Path -LiteralPath $msi)){
        if((Get-FileHash -LiteralPath $msi).Hash -ne '65C1C2C1709C6B95AA1EA5671D314FEEBE03803A1ECDB1386165C5E7C0C08556'){throw 'Incorrect Stream Deck installer.'}
        $process=Start-Process -FilePath "$env:SystemRoot\System32\msiexec.exe" -ArgumentList ('/i "'+$msi+'" /passive /norestart') -PassThru -Wait -WindowStyle Hidden
        if($process.ExitCode -notin 0,3010){throw "Stream Deck setup failed ($($process.ExitCode))."}
        if($process.ExitCode -eq 3010){Write-Warning 'Windows requests a restart.'}
    }else{Write-Warning 'Stream Deck host unavailable. Install StreamDeck.msi from the private kit.'}
}
if(!$testInstall -and (Get-Process -Name StreamDeck -ErrorAction SilentlyContinue)){throw 'Exit Stream Deck after installation and rerun setup to finish plugin synchronization.'}
Add-Type -AssemblyName System.IO.Compression.FileSystem
$stage=Join-Path ([IO.Path]::GetTempPath()) ('qlc-update-'+[guid]::NewGuid().ToString('N'))
[IO.Directory]::CreateDirectory($stage)|Out-Null
try{
if(!$Package){
    $Package=Join-Path $PSScriptRoot 'QLC-Live-1.5.6.zip'
    if(!(Test-Path -LiteralPath $Package)){
        $Package="$stage\update.zip"
        [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12
        Invoke-WebRequest -UseBasicParsing -Uri 'https://raw.githubusercontent.com/Maticcm/qlc-live/main/installer/QLC-Live-1.5.6.zip' -OutFile $Package
    }
}
if((Get-FileHash -LiteralPath $Package).Hash -ne $digest){throw 'Wrong update checksum. Download the matching Update.ps1 and ZIP again.'}
$source="$stage\payload"
[IO.Compression.ZipFile]::ExtractToDirectory((Resolve-Path -LiteralPath $Package).Path,$source)
$bundle="$source\Stream Deck XL\local.qlc.livexl.streamDeckPlugin"
[IO.Compression.ZipFile]::ExtractToDirectory($bundle,"$stage\deck")
$backup=Join-Path $Root ('Backups\Pre-1.5.6-'+[guid]::NewGuid().ToString('N'))
$changes=New-Object System.Collections.ArrayList
function Install-ChangedFiles([string]$From,[string]$To,[string]$Label){
    foreach($file in Get-ChildItem -LiteralPath $From -File -Recurse){
        $rel=$file.FullName.Substring($From.Length+1)
        $dst=Join-Path $To $rel
        $old=Join-Path $backup "$Label\$rel"
        $exists=Test-Path -LiteralPath $dst -PathType Leaf
        if($exists){
            if((Get-FileHash -LiteralPath $dst).Hash -eq (Get-FileHash -LiteralPath $file.FullName).Hash){continue}
            [IO.Directory]::CreateDirectory((Split-Path $old))|Out-Null
            Copy-Item -LiteralPath $dst -Destination $old
        }
        [IO.Directory]::CreateDirectory((Split-Path $dst))|Out-Null
        [void]$changes.Add(@{target=$dst;prior=$old;existed=$exists})
        Copy-Item -LiteralPath $file.FullName -Destination $dst -Force
    }
}
$env:PYTHONPATH=$null
$env:PYTHONHOME=$null
$env:PYTHONNOUSERSITE='1'
try{
    if(Test-Path -LiteralPath "$Root\QLC DJ\native\soundswitch.dll" -PathType Leaf){
        [IO.Directory]::CreateDirectory("$source\QLC DJ\native")|Out-Null
        Copy-Item -LiteralPath "$source\App\Plugins\soundswitch.dll" -Destination "$source\QLC DJ\native\soundswitch.dll"
    }
    & $py -I -B "$source\Live\score.py" "$Root\Live\Live.qxw" "$source\Live\Live.qxw"
    if($LASTEXITCODE){throw 'Score migration failed.'}
    Install-ChangedFiles $source $Root 'app'
    if(!$fresh -or $changes.Count){
        & $py -B -X utf8 "$Root\prepare.py" --check
        if($LASTEXITCODE){throw 'System check failed.'}
    }
    & $py -B -X utf8 "$Root\Live\check_school.py"
    if($LASTEXITCODE){throw 'Rig replay failed.'}
    $manifest=Get-Content -LiteralPath "$stage\deck\$pluginName\manifest.json" -Raw | ConvertFrom-Json
    if($manifest.UUID -ne 'local.qlc.livexl' -or $manifest.Version -ne '1.5.2.0'){throw 'Unexpected XL plugin.'}
    Install-ChangedFiles "$stage\deck\$pluginName" $deck 'plugin'
    foreach($file in 'manifest.json','plugin.mjs','bindings.cjs','keys.json','QLC Live XL.streamDeckProfile'){
        if((Get-FileHash -LiteralPath "$deck\$file").Hash -ne (Get-FileHash -LiteralPath "$stage\deck\$pluginName\$file").Hash){throw "XL verification failed for $file"}
    }
    Write-Host "Verified QLC Live XL $($manifest.Version) and the bundled profile."
    if($changes.Count){
        [IO.Directory]::CreateDirectory($backup)|Out-Null
        $changes | ConvertTo-Json | Set-Content -LiteralPath "$backup\changes.json" -Encoding UTF8
        Write-Host "Rollback files saved in $backup"
    }
}catch{
    foreach($change in $changes){
        if($change.existed){Copy-Item -LiteralPath $change.prior -Destination $change.target -Force}
        elseif(Test-Path -LiteralPath $change.target -PathType Leaf){Remove-Item -LiteralPath $change.target}
    }
    throw "Update failed. Previous files restored. $($_.Exception.Message)"
}
Write-Host "Verified QLC Live 1.5.6 at $Root. Updated $($changes.Count) files. Start Stream Deck and QLC Live normally."
}finally{
    $temp=[IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd('\')
    $actual=(Resolve-Path -LiteralPath $stage).Path
    if((Split-Path $actual) -eq $temp -and (Split-Path $actual -Leaf) -match '^qlc-update-[0-9a-f]{32}$'){
        Remove-Item -LiteralPath $actual -Recurse -Force -ErrorAction Continue
    }
}
