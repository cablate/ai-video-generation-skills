[CmdletBinding(SupportsShouldProcess)]
param(
    [Parameter(Mandatory = $true)]
    [string]$PortableRoot,

    [ValidateSet('Custom', 'Verified5080')]
    [string]$Profile = 'Custom',

    [ValidateRange(1, 65535)]
    [int]$Port = 8188,

    [Nullable[double]]$ReserveVramGiB,
    [switch]$FastDisk,
    [switch]$CacheNone,
    [switch]$DisablePinnedMemory,
    [switch]$ExpandableSegments,
    [string]$Destination,
    [switch]$Overwrite
)

$ErrorActionPreference = 'Stop'
$root = (Resolve-Path -LiteralPath $PortableRoot).Path
$python = Join-Path $root 'python_embeded\python.exe'
$main = Join-Path $root 'ComfyUI\main.py'
if (-not (Test-Path -LiteralPath $python -PathType Leaf)) {
    throw "Portable embedded Python was not found: $python"
}
if (-not (Test-Path -LiteralPath $main -PathType Leaf)) {
    throw "ComfyUI main.py was not found: $main"
}

if ($Profile -eq 'Verified5080') {
    $FastDisk = $true
    $CacheNone = $true
    $DisablePinnedMemory = $true
    $ExpandableSegments = $true
    if ($null -eq $ReserveVramGiB) { $ReserveVramGiB = 1.5 }
}

if ([string]::IsNullOrWhiteSpace($Destination)) {
    $Destination = Join-Path $root ($(if ($Profile -eq 'Verified5080') { 'run_minimax_h3_5080_verified.bat' } else { 'run_minimax_h3_custom.bat' }))
}
$destinationPath = [IO.Path]::GetFullPath($Destination)
if ([IO.Path]::GetDirectoryName($destinationPath).TrimEnd('\') -ne $root.TrimEnd('\')) {
    throw 'The launcher must be written directly inside PortableRoot so %~dp0 remains portable.'
}
if ((Test-Path -LiteralPath $destinationPath) -and -not $Overwrite) {
    throw "Destination exists. Pass -Overwrite to replace it: $destinationPath"
}

$arguments = @('-s', 'ComfyUI\main.py', '--windows-standalone-build')
if ($FastDisk) { $arguments += '--fast-disk' }
if ($CacheNone) { $arguments += '--cache-none' }
if ($DisablePinnedMemory) { $arguments += '--disable-pinned-memory' }
if ($null -ne $ReserveVramGiB) {
    if ($ReserveVramGiB -lt 0 -or $ReserveVramGiB -gt 128) { throw 'ReserveVramGiB must be between 0 and 128.' }
    $arguments += @('--reserve-vram', $ReserveVramGiB.ToString([Globalization.CultureInfo]::InvariantCulture))
}
if ($Port -ne 8188) { $arguments += @('--port', [string]$Port) }

$lines = @(
    '@echo off',
    'setlocal',
    'cd /d "%~dp0"'
)
if ($ExpandableSegments) {
    $lines += 'set "PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True"'
}
$lines += @(
    "rem Profile: $Profile. Review this host-specific launcher before use.",
    'python_embeded\python.exe ' + ($arguments -join ' '),
    'endlocal'
)

if ($PSCmdlet.ShouldProcess($destinationPath, "Write $Profile MiniMax-H3 launcher")) {
    [IO.File]::WriteAllLines($destinationPath, $lines, [Text.UTF8Encoding]::new($false))
}

[ordered]@{
    destination = $destinationPath
    profile = $Profile
    port = $Port
    arguments = $arguments
    inferred_from_hardware = $false
    requires_minimal_render_proof = $true
} | ConvertTo-Json -Depth 4
