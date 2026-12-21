# Windows PowerShell 5.1+, per-user update of a provisioned QLC Live installation.
param([string]$Root, [string]$Package)
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
$digest = 'FCA01326F52FD34A6002DF4AFA76B46E97B366B8A444DFE3F2BD05AD3AA9251D'
if(!$Root){
    $link=Join-Path ([Environment]::GetFolderPath('DesktopDirectory')) 'QLC Live.lnk'
    if(Test-Path -LiteralPath $link){
        $target=(New-Object -ComObject WScript.Shell).CreateShortcut($link).TargetPath
        if($target -and (Split-Path $target -Leaf) -eq 'Start Live.cmd'){$Root=Split-Path $target}
    }
    if(!$Root){$Root=Join-Path $env:LOCALAPPDATA 'Programs\QLC Live'}
}
$Root=(Resolve-Path -LiteralPath $Root).Path
$py=Join-Path $Root 'runtime\Scripts\python.exe'
foreach($item in @($py,"$Root\Live\physical.json","$Root\Live\Live.qxw","$Root\App\Plugins\soundswitch.dll","$Root\QLC DJ\local_qlc.py")){
    if(!(Test-Path -LiteralPath $item -PathType Leaf)){throw "Missing $item. Use the complete school installation before applying this update."}
}
if((Get-FileHash -LiteralPath "$Root\App\qlcplus5.exe").Hash -ne 'E97AC1410814E62A0E95D3588BB2AA138305CF75DEAC4F313000BF1810FD9B2B'){throw 'Expected the QLC Live 5.3.0 Windows x64 build.'}
if(Get-Process -Name qlcplus5 -ErrorAction SilentlyContinue){throw 'Close QLC+ before updating.'}
if(Get-NetTCPConnection -State Listen -LocalPort 18490,18494,18495 -ErrorAction SilentlyContinue){throw 'Close the running Live engine before updating.'}
$testInstall=Test-Path -LiteralPath "$Root\TestPlugins"
$deckRoot=if($testInstall){"$Root\TestPlugins"}else{Join-Path $env:APPDATA 'Elgato\StreamDeck\Plugins'}
$pluginName='local.qlc.livexl.sdPlugin'
$deck=Join-Path $deckRoot $pluginName
if(!$testInstall -and (Test-Path -LiteralPath $deck) -and (Get-Process -Name StreamDeck -ErrorAction SilentlyContinue)){
    throw 'Exit Stream Deck in the system tray and rerun Update. No files have been changed.'
}
Add-Type -AssemblyName System.IO.Compression.FileSystem
$stage=Join-Path ([IO.Path]::GetTempPath()) ('qlc-update-'+[guid]::NewGuid().ToString('N'))
[IO.Directory]::CreateDirectory($stage)|Out-Null
try{
if(!$Package){
    $Package=Join-Path $PSScriptRoot 'QLC-Live-1.5.1.zip'
    if(!(Test-Path -LiteralPath $Package)){
        $Package="$stage\update.zip"
        [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12
        Invoke-WebRequest -UseBasicParsing -Uri 'https://raw.githubusercontent.com/Maticcm/qlc-live/main/installer/QLC-Live-1.5.1.zip' -OutFile $Package
    }
}
if((Get-FileHash -LiteralPath $Package).Hash -ne $digest){throw 'Wrong update checksum. Download the matching Update.ps1 and ZIP again.'}
$source="$stage\payload"
[IO.Compression.ZipFile]::ExtractToDirectory((Resolve-Path -LiteralPath $Package).Path,$source)
$bundle="$source\Stream Deck XL\local.qlc.livexl.streamDeckPlugin"
[IO.Compression.ZipFile]::ExtractToDirectory($bundle,"$stage\deck")
$backup=Join-Path $Root ('Backups\Pre-1.5.1-'+[guid]::NewGuid().ToString('N'))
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
    Install-ChangedFiles $source $Root 'app'
    & $py -B -X utf8 "$Root\prepare.py" --check
    if($LASTEXITCODE){throw 'System check failed.'}
    & $py -B -X utf8 "$Root\Live\check_school.py"
    if($LASTEXITCODE){throw 'Rig replay failed.'}
    if(Test-Path -LiteralPath "$deck\manifest.json"){
        Install-ChangedFiles "$stage\deck\$pluginName" $deck 'plugin'
    }else{Write-Warning "XL plugin not installed. Open $Root\Stream Deck XL\local.qlc.livexl.streamDeckPlugin to install it."}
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
Write-Host "Verified QLC Live 1.5.1 at $Root. Updated $($changes.Count) files. Start Stream Deck and QLC Live normally."
}finally{
    $temp=[IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd('\')
    $actual=(Resolve-Path -LiteralPath $stage).Path
    if((Split-Path $actual) -eq $temp -and (Split-Path $actual -Leaf) -match '^qlc-update-[0-9a-f]{32}$'){
        Remove-Item -LiteralPath $actual -Recurse -Force -ErrorAction Continue
    }
}
