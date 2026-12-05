# stud-animal-premium: build, render and export one animal spec in headless Blender.
#   powershell -File scripts/run.ps1 <animal.py> [all|render|anim|export] [outdir]
param([Parameter(Mandatory = $true)][string]$Spec, [string]$Mode = 'all', [string]$Out = '')
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$blender = $env:BLENDER_EXE
if (-not $blender) {
    $cands = Get-ChildItem 'C:\Program Files\Blender Foundation' -Directory -ErrorAction SilentlyContinue |
        Sort-Object Name -Descending | ForEach-Object { Join-Path $_.FullName 'blender.exe' } | Where-Object { Test-Path $_ }
    $blender = $cands | Select-Object -First 1
}
if (-not $blender) { throw 'Blender not found: set $env:BLENDER_EXE' }
$spec = (Resolve-Path $Spec).Path
$ErrorActionPreference = 'Continue'   # Blender writes warnings to stderr
$args2 = @('-b', '--factory-startup', '--python', (Join-Path $here 'studanimal.py'), '--', $spec, $Mode)
if ($Out) { $args2 += $Out }
& $blender @args2 2>&1 | Where-Object { $_ -match 'ANIMAL_RESULT|Error|Traceback|assert|File "' } | ForEach-Object { $_ }
if ($Mode -in @('all', 'anim')) {
    $name = (Select-String -Path $spec -Pattern "^NAME\s*=\s*'([^']+)'").Matches[0].Groups[1].Value
    $outDir = if ($Out) { $Out } else { Join-Path (Split-Path -Parent $spec) "out\$name" }
    py (Join-Path $here 'frames_to_gif.py') $outDir $name
}
