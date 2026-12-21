param([string]$OutputName='wallvideo.dll')
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
$qt=(Resolve-Path '../../../work/qt/6.10.2/mingw_64').Path
$compiler=(Resolve-Path '../../../work/qt/Tools/mingw1310_64/bin').Path
$env:PATH="$compiler;$qt/bin;$env:PATH"
& "$qt/bin/moc.exe" "-I$qt/include" monitor.cpp -o monitor.moc
if ($LASTEXITCODE) {throw 'moc failed'}
& "$compiler/g++.exe" -shared -std=c++17 -O2 -s -DNDEBUG "-I$qt/include" "-I$qt/include/QtCore" "-I$qt/include/QtQml" "-I$qt/include/QtQuick" "-I$qt/include/QtGui" monitor.cpp "-L$qt/lib" -lQt6Quick -lQt6Qml -lQt6Gui -lQt6Core -o $OutputName
if ($LASTEXITCODE) {throw 'Build failed'}
