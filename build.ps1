# Rebuilds every output from model/residence.py. Options: -Quick (rough light bake), -Renders (redo the 28 views)
param([switch]$Quick, [switch]$Renders)
$ErrorActionPreference = 'Stop'; Set-Location $PSScriptRoot; $env:PYTHONIOENCODING = 'utf8'
$py = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'; $bl = Join-Path $PSScriptRoot 'tools\blender-5.3.1-windows-x64\blender.exe'
New-Item -ItemType Directory -Force output\logs | Out-Null
function Invoke-Step($name, $exe, $list) { Write-Host "== $name"; & $exe @list | Out-File -Encoding utf8 "output\logs\$($name -replace '\W+','-').log"; if ($LASTEXITCODE -ne 0) { throw "$name failed. See output\logs" } }
Invoke-Step 'Check the model' $py @('model\compile.py')
if (Select-String -Path output\data\checks.json -Pattern '"FAIL"' -Quiet) { throw 'A model check failed. See output\data\checks.json' }
Invoke-Step 'IFC' $py @('model\ifc_export.py')
Invoke-Step 'Blender model' $bl @('-b', '--factory-startup', '-P', 'model\blender_build.py')
if ($Renders) { Invoke-Step 'Rendered views' $bl @('-b', 'output\blender\onuh-residence.blend', '-P', 'model\render.py', '--', '--res', '1920', '--spp', '144') }
Invoke-Step 'Drawings' $py @('model\drawings.py')
Invoke-Step 'Design report' $py @('model\make_docs.py')
$bake = @('-b', '--factory-startup', '-P', 'model\blender_build.py', '--', '--glb'); if ($Quick) { $bake += '--fast' }
Invoke-Step 'GLB and baked light' $bl $bake
Invoke-Step 'Browser app' $py @('tools\build_app.py')
Write-Host 'Done. Open app\dist\index.html'
