# Windows PowerShell 5.1 x64. Keep existing settings and profiles.
param([string]$TestRoot)
$ErrorActionPreference='Stop'
$ProgressPreference='SilentlyContinue'
if(![Environment]::Is64BitProcess){throw 'Use 64-bit Windows 11 and INSTALL.cmd.'}
$verify=[bool]$TestRoot
$media=Join-Path $PSScriptRoot 'Packages'
$dest=Join-Path $env:LOCALAPPDATA 'Programs\QLC Live'
$pluginRoot=Join-Path $env:APPDATA 'Elgato\StreamDeck\Plugins'
if($verify){
    $dest=[IO.Path]::GetFullPath($TestRoot)
    if(Test-Path -LiteralPath $dest){throw 'Use a new empty test location.'}
    $pluginRoot=Join-Path $dest 'TestPlugins'
}
$checks=@{
 'Lighting.zip'='f7b669605a04595e3d85fb2027ffbdfabc5ea3ba6d43f7db40785ed4588a0179'
 'StreamDeck.msi'='65c1c2c1709c6b95aa1ea5671d314feebe03803a1ecdb1386165c5e7c0c08556'
 'VC_redist.x64.exe'='cc0ff0eb1dc3f5188ae6300faef32bf5beeba4bdd6e8e445a9184072096b713b'
}
function Confirm-FileHash([string]$Path,[string]$Expected) {
    if((Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash -ne $Expected){throw "File check failed for $Path. Use an intact copy."}
}
function Invoke-SetupPackage([string]$Path,[string]$Options) {
    $process=Start-Process -FilePath $Path -ArgumentList $Options -WorkingDirectory $env:TEMP -PassThru -Wait -WindowStyle Hidden
    if($process.ExitCode -eq 3010){Write-Warning 'Windows requests a restart after setup.'}
    elseif($process.ExitCode -ne 0){throw "Installer $Path returned $($process.ExitCode)."}
}
function Find-Python312 {
    $choices=@()
    foreach($key in @('HKCU:\Software\Python\PythonCore\3.12\InstallPath','HKLM:\Software\Python\PythonCore\3.12\InstallPath')){
        if(Test-Path -LiteralPath $key){$choices+=(Get-Item -LiteralPath $key).GetValue('ExecutablePath')}
    }
    $choices+=@("$env:LOCALAPPDATA\Programs\Python\Python312\python.exe","$env:ProgramFiles\Python312\python.exe")
    foreach($exe in $choices){
        if($exe -and (Test-Path -LiteralPath $exe -PathType Leaf)){
            & $exe -I -B -c "import sys,venv,struct;sys.exit(0 if sys.version_info[:2]==(3,12) and struct.calcsize('P')==8 else 1)"
            if($LASTEXITCODE -eq 0){return $exe}
        }
    }
}
Write-Host '[1/5] Checking installation files'
foreach($file in $checks.Keys){Confirm-FileHash (Join-Path $media $file) $checks[$file]}
$env:PYTHONHOME=$null
$env:PYTHONPATH=$null
$env:PYTHONNOUSERSITE='1'
$env:PYTHONUTF8='1'
$env:PYTHONDONTWRITEBYTECODE='1'
Add-Type -AssemblyName System.IO.Compression.FileSystem
Write-Host '[2/5] Checking Windows runtime and Python 3.12 x64'
$vc=Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\VisualStudio\14.0\VC\Runtimes\x64' -ErrorAction SilentlyContinue
if(!$verify -and (!$vc.Installed -or [version]($vc.Version.TrimStart('v')) -lt [version]'14.44.35211.0')){
    Invoke-SetupPackage (Join-Path $media 'VC_redist.x64.exe') '/install /passive /norestart'
}
$python=Find-Python312
if(!$python){
    if($verify){throw 'Test requires a local Python 3.12 x64 installation.'}
    Write-Host 'Downloading the signed Python installer from python.org'
    [Net.ServicePointManager]::SecurityProtocol=[Net.SecurityProtocolType]::Tls12
    $download=Join-Path $env:TEMP ("qlc-live-python-"+[guid]::NewGuid().ToString('N')+'.exe')
    try{
        Invoke-WebRequest -UseBasicParsing -Uri 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe' -OutFile $download
        Confirm-FileHash $download '67b5635e80ea51072b87941312d00ec8927c4db9ba18938f7ad2d27b328b95fb'
        if((Get-AuthenticodeSignature -LiteralPath $download).Status -ne 'Valid'){throw 'Python installer signature could not be verified.'}
        Invoke-SetupPackage $download '/passive InstallAllUsers=0 PrependPath=0 Include_launcher=0 Include_test=0 Include_doc=0 Include_pip=1 Shortcuts=0 AssociateFiles=0'
    }finally{if(Test-Path -LiteralPath $download){Remove-Item -LiteralPath $download}}
    $python=Find-Python312
    if(!$python){throw 'Python setup did not register 64-bit Python 3.12. Restart Windows and rerun setup.'}
}
Write-Host "Using $python"
Write-Host '[3/5] Installing QLC+, LED engine, SoundSwitch and shows'
$marker=Join-Path $dest '.kit-version'
if((Test-Path -LiteralPath $dest) -and (!(Test-Path -LiteralPath $marker) -or (Get-Content -LiteralPath $marker -Raw).Trim() -ne $checks['Lighting.zip'])){
    $dest+=' '+(Get-Date -Format yyyyMMdd-HHmmss)
    $marker=Join-Path $dest '.kit-version'
    Write-Host 'Keeping the older installation and its settings.'
}
$fresh=!(Test-Path -LiteralPath $dest)
if($fresh){[IO.Compression.ZipFile]::ExtractToDirectory((Join-Path $media 'Lighting.zip'),$dest)}
$runtime=Join-Path $dest 'runtime'
& $python -I -B -m venv --without-pip $runtime
if($LASTEXITCODE){throw 'Creating the application Python environment failed.'}
$py=Join-Path $runtime 'Scripts\python.exe'
Confirm-FileHash "$dest\App\qlcplus5.exe" 'E97AC1410814E62A0E95D3588BB2AA138305CF75DEAC4F313000BF1810FD9B2B'
$driver="$dest\App\Plugins\soundswitch.dll"
$updatedDriver='0049A4A8D1F38245FD521238DE85B0A5DF7BC9CE852EE90B4235DDE53E72CB4D'
if($fresh -or (Get-FileHash -LiteralPath $driver).Hash -ne $updatedDriver){
    Confirm-FileHash "$dest\App\Plugins\soundswitch.dll" '26DAE5C5F4C7BF8A668C1DF9077B60A8124CCCEA68368E0CE72592A8ED332F9D'
}
$mode=if($fresh){'--install'}else{'--check'}
& $py -B -X utf8 "$dest\prepare.py" $mode
if($LASTEXITCODE){throw "Application check failed under $dest. See the first error above."}
if($fresh){Set-Content -LiteralPath $marker -Value $checks['Lighting.zip'] -Encoding ASCII}
Write-Host '[4/5] Setting up the Stream Deck XL profile'
$deck="$env:ProgramFiles\Elgato\StreamDeck\StreamDeck.exe"
$bundle=Join-Path $dest 'Stream Deck XL\local.qlc.livexl.streamDeckPlugin'
$plugin=Join-Path $pluginRoot 'local.qlc.livexl.sdPlugin'
if(!(Test-Path -LiteralPath $plugin)){
    [IO.Directory]::CreateDirectory($pluginRoot)|Out-Null
    [IO.Compression.ZipFile]::ExtractToDirectory($bundle,$pluginRoot)
    if(!$verify -and (Get-Process -Name StreamDeck -ErrorAction SilentlyContinue)){Write-Warning 'Exit Stream Deck from the tray and reopen it once to load QLC Live XL.'}
}else{Write-Host "Keeping your existing plugin. To update it manually, open $bundle"}
if(!$verify -and !(Test-Path -LiteralPath $deck)){
    try{Invoke-SetupPackage "$env:SystemRoot\System32\msiexec.exe" ('/i "' + (Join-Path $media 'StreamDeck.msi') + '" /passive /norestart')}
    catch{Write-Warning "Stream Deck setup needs attention. $($_.Exception.Message) Run Packages\StreamDeck.msi to finish. The desk also works independently."}
}
Write-Host '[5/5] Finishing'
if($verify){Write-Host "Isolated installation verified in $dest";exit 0}
$shell=New-Object -ComObject WScript.Shell
foreach($folder in @('DesktopDirectory','Programs')){
    $dir=[Environment]::GetFolderPath($folder)
    if(!$dir){continue}
    $lnk=Join-Path $dir 'QLC Live.lnk'
    if(Test-Path -LiteralPath $lnk){
        $prior=$shell.CreateShortcut($lnk)
        if($prior.TargetPath -ne "$dest\Start Live.cmd"){$lnk=Join-Path $dir ("QLC Live "+(Get-Date -Format yyyyMMdd-HHmmss)+'.lnk')}
    }
    $shortcut=$shell.CreateShortcut($lnk)
    $shortcut.TargetPath="$dest\Start Live.cmd"
    $shortcut.WorkingDirectory=$dest
    $shortcut.IconLocation="$dest\App\qlcplus5.exe,0"
    $shortcut.Save()
}
Write-Host "Installed in $dest"
Write-Host 'Check your physical.json calibration before launch. The school build can select Micro under blackout.'
Write-Host 'Select QLC Live XL on your Stream Deck. Use Check system.cmd in the installed folder for diagnostics.'
exit 0

