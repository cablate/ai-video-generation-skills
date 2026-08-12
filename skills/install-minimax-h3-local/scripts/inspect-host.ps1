param(
    [string]$InstallRoot = "$env:USERPROFILE\AI\MiniMax-H3"
)

$ErrorActionPreference = 'Stop'

function Get-CommandInfo([string]$Name) {
    $cmd = Get-Command $Name -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($cmd) { return $cmd.Source }
    return $null
}

$gpu = $null
if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) {
    $line = & nvidia-smi --query-gpu=name,driver_version,memory.total,memory.used,memory.free,utilization.gpu --format=csv,noheader,nounits 2>$null | Select-Object -First 1
    if ($line) {
        $parts = $line -split ',\s*'
        $gpu = [ordered]@{
            name = $parts[0]
            driver_version = $parts[1]
            memory_total_mib = [int]$parts[2]
            memory_used_mib = [int]$parts[3]
            memory_free_mib = [int]$parts[4]
            utilization_percent = [int]$parts[5]
        }
    }
}

$os = Get-CimInstance Win32_OperatingSystem
$cpu = Get-CimInstance Win32_Processor | Select-Object -First 1
$pagefiles = @(Get-CimInstance Win32_PageFileUsage -ErrorAction SilentlyContinue | ForEach-Object {
    [ordered]@{ name = $_.Name; allocated_mb = $_.AllocatedBaseSize; current_usage_mb = $_.CurrentUsage; peak_usage_mb = $_.PeakUsage }
})
$automaticPagefile = (Get-CimInstance Win32_ComputerSystem).AutomaticManagedPagefile

$drives = @(Get-PSDrive -PSProvider FileSystem | ForEach-Object {
    [ordered]@{ name = $_.Name; root = $_.Root; used_gib = [math]::Round($_.Used / 1GB, 2); free_gib = [math]::Round($_.Free / 1GB, 2) }
})

$identity = [Security.Principal.WindowsIdentity]::GetCurrent()
$principal = [Security.Principal.WindowsPrincipal]::new($identity)

$result = [ordered]@{
    timestamp = (Get-Date).ToString('o')
    is_administrator = $principal.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
    os = [ordered]@{ caption = $os.Caption; version = $os.Version; build = $os.BuildNumber }
    cpu = $cpu.Name
    ram_total_gib = [math]::Round($os.TotalVisibleMemorySize * 1KB / 1GB, 2)
    ram_free_gib = [math]::Round($os.FreePhysicalMemory * 1KB / 1GB, 2)
    gpu = $gpu
    drives = $drives
    pagefile = [ordered]@{ automatic = $automaticPagefile; entries = $pagefiles }
    tools = [ordered]@{
        git = Get-CommandInfo 'git'
        uv = Get-CommandInfo 'uv'
        seven_zip = Get-CommandInfo '7z'
        python = Get-CommandInfo 'python'
        wsl = Get-CommandInfo 'wsl'
    }
    install_root = $InstallRoot
    install_root_exists = Test-Path -LiteralPath $InstallRoot
}

$result | ConvertTo-Json -Depth 8
