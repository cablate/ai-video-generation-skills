param(
    [Parameter(Mandatory = $true)]
    [string]$SourceVideo,
    [Parameter(Mandatory = $true)]
    [string]$Output,
    [Parameter(Mandatory = $true)]
    [string]$ComfyRoot,
    [string]$ComfyUrl = 'http://127.0.0.1:8188',
    [string]$ModelName = 'RealESRGAN_x2plus.pth',
    [string]$FilenamePrefix = 'codex/upscale/realesrgan_x2',
    [int]$TimeoutSeconds = 900,
    [switch]$AllowBusy,
    [switch]$KeepInputCopy,
    [string]$SummaryJson
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'

if ($TimeoutSeconds -lt 1) {
    throw 'TimeoutSeconds must be positive.'
}
if (-not (Test-Path -LiteralPath $SourceVideo -PathType Leaf)) {
    throw "Source video does not exist: $SourceVideo"
}

$resolvedRoot = (Resolve-Path -LiteralPath $ComfyRoot).Path
if (Test-Path -LiteralPath (Join-Path $resolvedRoot 'ComfyUI\input')) {
    $comfyAppRoot = Join-Path $resolvedRoot 'ComfyUI'
} elseif (Test-Path -LiteralPath (Join-Path $resolvedRoot 'input')) {
    $comfyAppRoot = $resolvedRoot
} else {
    throw 'ComfyRoot must be either the portable root or the ComfyUI application root.'
}
$inputRoot = Join-Path $comfyAppRoot 'input'
$outputRoot = Join-Path $comfyAppRoot 'output'
$resolvedOutput = [IO.Path]::GetFullPath($Output)
$outputDirectory = Split-Path -Parent $resolvedOutput
if (-not (Test-Path -LiteralPath $outputDirectory)) {
    New-Item -ItemType Directory -Path $outputDirectory -Force | Out-Null
}

$baseUrl = $ComfyUrl.TrimEnd('/')
$queue = Invoke-RestMethod -Uri "$baseUrl/queue" -Method Get
$runningCount = @($queue.queue_running).Count
$pendingCount = @($queue.queue_pending).Count
if (($runningCount -gt 0 -or $pendingCount -gt 0) -and -not $AllowBusy) {
    throw "ComfyUI queue is not idle: $runningCount running, $pendingCount pending."
}

$requiredNodes = @(
    'LoadVideo',
    'GetVideoComponents',
    'UpscaleModelLoader',
    'ImageUpscaleWithModel',
    'CreateVideo',
    'SaveVideo'
)
$objectInfo = Invoke-RestMethod -Uri "$baseUrl/object_info" -Method Get
foreach ($nodeName in $requiredNodes) {
    if (-not $objectInfo.PSObject.Properties[$nodeName]) {
        throw "Required ComfyUI node is unavailable: $nodeName"
    }
}
$modelOptions = @($objectInfo.UpscaleModelLoader.input.required.model_name[1].options)
if ($ModelName -notin $modelOptions) {
    throw "Upscale model is unavailable: $ModelName. Available: $($modelOptions -join ', ')"
}

$sourceExtension = [IO.Path]::GetExtension($SourceVideo)
$inputName = "codex_upscale_$([guid]::NewGuid().ToString('N'))$sourceExtension"
$inputCopy = Join-Path $inputRoot $inputName
$copiedInput = $false
$startedAt = Get-Date

try {
    Copy-Item -LiteralPath $SourceVideo -Destination $inputCopy
    $copiedInput = $true

    $prompt = [ordered]@{
        '1' = [ordered]@{
            class_type = 'LoadVideo'
            inputs = [ordered]@{ file = $inputName }
        }
        '2' = [ordered]@{
            class_type = 'GetVideoComponents'
            inputs = [ordered]@{ video = @('1', 0) }
        }
        '3' = [ordered]@{
            class_type = 'UpscaleModelLoader'
            inputs = [ordered]@{ model_name = $ModelName }
        }
        '4' = [ordered]@{
            class_type = 'ImageUpscaleWithModel'
            inputs = [ordered]@{
                upscale_model = @('3', 0)
                image = @('2', 0)
            }
        }
        '5' = [ordered]@{
            class_type = 'CreateVideo'
            inputs = [ordered]@{
                images = @('4', 0)
                audio = @('2', 1)
                fps = @('2', 2)
                bit_depth = 8
            }
        }
        '6' = [ordered]@{
            class_type = 'SaveVideo'
            inputs = [ordered]@{
                video = @('5', 0)
                filename_prefix = $FilenamePrefix
                format = 'mp4'
                codec = 'auto'
            }
        }
    }
    $clientId = "codex-realesrgan-$([guid]::NewGuid().ToString('N'))"
    $request = [ordered]@{
        prompt = $prompt
        client_id = $clientId
    } | ConvertTo-Json -Depth 20 -Compress
    $queued = Invoke-RestMethod -Uri "$baseUrl/prompt" -Method Post -ContentType 'application/json' -Body $request
    $promptId = [string]$queued.prompt_id
    if ([string]::IsNullOrWhiteSpace($promptId)) {
        throw 'ComfyUI did not return a prompt_id.'
    }

    $deadline = (Get-Date).AddSeconds($TimeoutSeconds)
    $historyEntry = $null
    while ((Get-Date) -lt $deadline) {
        $history = Invoke-RestMethod -Uri "$baseUrl/history/$promptId" -Method Get
        $property = $history.PSObject.Properties[$promptId]
        if ($property) {
            $candidate = $property.Value
            if ($candidate.status.completed) {
                $historyEntry = $candidate
                break
            }
            if ([string]$candidate.status.status_str -eq 'error') {
                throw "ComfyUI reported an execution error for prompt $promptId."
            }
        }
        Start-Sleep -Milliseconds 500
    }
    if (-not $historyEntry) {
        throw "Timed out after $TimeoutSeconds seconds waiting for prompt $promptId."
    }
    if ([string]$historyEntry.status.status_str -ne 'success') {
        throw "ComfyUI prompt did not succeed: $($historyEntry.status.status_str)"
    }

    $saveOutput = $historyEntry.outputs.'6'
    $mediaCandidates = @()
    if ($saveOutput.PSObject.Properties['images']) {
        $mediaCandidates += @($saveOutput.images)
    }
    if ($saveOutput.PSObject.Properties['videos']) {
        $mediaCandidates += @($saveOutput.videos)
    }
    $media = $mediaCandidates | Where-Object { $_.filename } | Select-Object -First 1
    if (-not $media) {
        throw 'SaveVideo completed but history did not contain an output filename.'
    }
    $generatedPath = Join-Path $outputRoot ([string]$media.subfolder)
    $generatedPath = Join-Path $generatedPath ([string]$media.filename)
    if (-not (Test-Path -LiteralPath $generatedPath -PathType Leaf)) {
        throw "Generated media is missing: $generatedPath"
    }
    Copy-Item -LiteralPath $generatedPath -Destination $resolvedOutput -Force

    $summary = [ordered]@{
        output = $resolvedOutput
        source = (Resolve-Path -LiteralPath $SourceVideo).Path
        model = $ModelName
        prompt_id = $promptId
        comfy_url = $baseUrl
        queue_before = [ordered]@{
            running = $runningCount
            pending = $pendingCount
        }
        elapsed_seconds = [math]::Round(((Get-Date) - $startedAt).TotalSeconds, 2)
        comfy_output = (Resolve-Path -LiteralPath $generatedPath).Path
        input_copy_retained = [bool]$KeepInputCopy
    }
    if ($SummaryJson) {
        $resolvedSummary = [IO.Path]::GetFullPath($SummaryJson)
        $summaryDirectory = Split-Path -Parent $resolvedSummary
        if (-not (Test-Path -LiteralPath $summaryDirectory)) {
            New-Item -ItemType Directory -Path $summaryDirectory -Force | Out-Null
        }
        $summary | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $resolvedSummary -Encoding UTF8
    }
    $summary | ConvertTo-Json -Depth 8
}
finally {
    if ($copiedInput -and -not $KeepInputCopy -and (Test-Path -LiteralPath $inputCopy -PathType Leaf)) {
        Remove-Item -LiteralPath $inputCopy -Force
    }
}
