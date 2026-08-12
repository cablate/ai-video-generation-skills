param(
    [string]$ManifestPath = "$PSScriptRoot\manifest.json",
    [string]$ComfyRoot = (Join-Path ([Environment]::GetFolderPath('UserProfile')) 'AI\MiniMax-H3\ComfyUI_windows_portable'),
    [string]$RunDirectory = (Join-Path ([Environment]::GetFolderPath('MyDocuments')) ('H3-Benchmarks\run-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))),
    [string]$ComfyUrl = "http://127.0.0.1:8188",
    [string]$BaseGraphUrl,
    [string]$BaseGraphPath,
    [switch]$AllowConcurrentGpuApp,
    [string[]]$HeavyGpuProcessNames = @("Overwatch", "PathOfExile", "PathOfExileSteam"),
    [string]$CaseId
)

$ErrorActionPreference = "Stop"
$server = $ComfyUrl.TrimEnd('/')
$baseGraphServer = if ($BaseGraphUrl) { $BaseGraphUrl.TrimEnd('/') } else { $server }
$manifest = Get-Content -LiteralPath $ManifestPath -Raw -Encoding UTF8 | ConvertFrom-Json

# Accept either the portable bundle root (...\ComfyUI_windows_portable) or the
# ComfyUI application root (...\ComfyUI_windows_portable\ComfyUI). This avoids
# silently constructing ...\ComfyUI\ComfyUI\output when callers already pass
# the application directory.
$portableOutputRoot = Join-Path $ComfyRoot "ComfyUI\output"
$applicationOutputRoot = Join-Path $ComfyRoot "output"
if (Test-Path -LiteralPath $portableOutputRoot -PathType Container) {
    $ComfyOutputRoot = $portableOutputRoot
} elseif (Test-Path -LiteralPath $applicationOutputRoot -PathType Container) {
    $ComfyOutputRoot = $applicationOutputRoot
} else {
    throw "Cannot locate ComfyUI output directory from ComfyRoot '$ComfyRoot'."
}
if ($CaseId) {
    $selectedCases = @($manifest.cases | Where-Object { $_.id -eq $CaseId })
    if ($selectedCases.Count -ne 1) {
        throw "CaseId '$CaseId' matched $($selectedCases.Count) cases; expected exactly one."
    }
    $manifest.cases = $selectedCases
}
New-Item -ItemType Directory -Path $RunDirectory -Force | Out-Null

$knownHeavyGpuApps = @(
    foreach ($processName in $HeavyGpuProcessNames) {
        Get-Process -Name $processName -ErrorAction SilentlyContinue
    }
)
if ($knownHeavyGpuApps.Count -gt 0 -and -not $AllowConcurrentGpuApp) {
    $runningNames = @($knownHeavyGpuApps.ProcessName | Sort-Object -Unique) -join ", "
    throw "A known heavy GPU application is running ($runningNames). Close it before H3 generation, extend -HeavyGpuProcessNames for another local workload, or pass -AllowConcurrentGpuApp only when shared GPU load is intentional."
}

function Get-H3BaseGraph {
    if ($BaseGraphPath) {
        if (-not (Test-Path -LiteralPath $BaseGraphPath -PathType Leaf)) {
            throw "BaseGraphPath does not exist: '$BaseGraphPath'."
        }
        $savedGraph = Get-Content -LiteralPath $BaseGraphPath -Raw -Encoding UTF8 | ConvertFrom-Json
        if (-not ($savedGraph.PSObject.Properties.Value.class_type -contains "MiniMaxH3ImageToVideo")) {
            throw "BaseGraphPath is not an expanded MiniMax-H3 API graph."
        }
        return $savedGraph
    }
    $history = Invoke-RestMethod "$baseGraphServer/history"
    $candidate = $history.PSObject.Properties.Value |
        Where-Object {
            $_.status.status_str -eq "success" -and
            ($_.prompt[2].PSObject.Properties.Value.class_type -contains "MiniMaxH3ImageToVideo")
        } |
        Select-Object -Last 1
    if (-not $candidate) { throw "No successful expanded MiniMax-H3 API graph exists in ComfyUI history." }
    return $candidate.prompt[2]
}

function Get-NodeIdByClass($graph, [string]$classType) {
    $node = $graph.PSObject.Properties | Where-Object { $_.Value.class_type -eq $classType } | Select-Object -First 1
    if (-not $node) { throw "Missing node class: $classType" }
    return $node.Name
}

$queue = Invoke-RestMethod "$server/queue"
if ($queue.queue_running.Count -or $queue.queue_pending.Count) { throw "ComfyUI queue must be empty before the benchmark starts." }

$baseJson = (Get-H3BaseGraph | ConvertTo-Json -Depth 40 -Compress)
$results = @()

foreach ($case in $manifest.cases) {
    $graph = $baseJson | ConvertFrom-Json
    $videoNode = Get-NodeIdByClass $graph "MiniMaxH3ImageToVideo"
    $durationNode = Get-NodeIdByClass $graph "PrimitiveFloat"
    $noiseNode = Get-NodeIdByClass $graph "RandomNoise"
    $saveNode = Get-NodeIdByClass $graph "SaveVideo"
    $resolutionNode = Get-NodeIdByClass $graph "ResolutionSelector"
    $schedulerNode = Get-NodeIdByClass $graph "BasicScheduler"
    $samplerNode = Get-NodeIdByClass $graph "KSamplerSelect"

    # The base graph can come from a prior I2VA/FL2VA run. Reset optional image
    # conditioning before applying the current case so a T2VA case never inherits
    # a stale first or last frame.
    foreach ($inputName in @("first_frame", "last_frame")) {
        if ($graph.$videoNode.inputs.PSObject.Properties.Name -contains $inputName) {
            $graph.$videoNode.inputs.PSObject.Properties.Remove($inputName)
        }
    }
    foreach ($injectedNodeId in @("codex_first_frame", "codex_last_frame")) {
        if ($graph.PSObject.Properties.Name -contains $injectedNodeId) {
            $graph.PSObject.Properties.Remove($injectedNodeId)
        }
    }
    foreach ($index in 0..8) {
        $inputName = "ref_image_$index"
        $nodeName = "codex_ref_image_$index"
        if ($graph.$videoNode.inputs.PSObject.Properties.Name -contains $inputName) {
            $graph.$videoNode.inputs.PSObject.Properties.Remove($inputName)
        }
        if ($graph.PSObject.Properties.Name -contains $nodeName) {
            $graph.PSObject.Properties.Remove($nodeName)
        }
    }
    if ($graph.$videoNode.inputs.PSObject.Properties.Name -contains "ref_images") {
        $graph.$videoNode.inputs.PSObject.Properties.Remove("ref_images")
    }
    foreach ($groupName in @("ref_videos", "ref_video_audios", "ref_audios")) {
        if ($graph.$videoNode.inputs.PSObject.Properties.Name -contains $groupName) {
            $graph.$videoNode.inputs.PSObject.Properties.Remove($groupName)
        }
    }
    foreach ($index in 0..2) {
        foreach ($nodeName in @("codex_ref_video_$index", "codex_ref_components_$index", "codex_ref_audio_$index")) {
            if ($graph.PSObject.Properties.Name -contains $nodeName) {
                $graph.PSObject.Properties.Remove($nodeName)
            }
        }
    }

    $graph.$videoNode.inputs.prompt = [string]$case.prompt
    $graph.$durationNode.inputs.value = [double]$manifest.duration
    $graph.$noiseNode.inputs.noise_seed = [long]$case.seed
    $graph.$saveNode.inputs.filename_prefix = [string]$case.output_prefix
    $requestedSteps = $null
    if ($case.PSObject.Properties.Name -contains "steps") {
        $requestedSteps = [int]$case.steps
    } elseif ($manifest.PSObject.Properties.Name -contains "steps") {
        $requestedSteps = [int]$manifest.steps
    }
    if ($null -ne $requestedSteps) {
        if ($requestedSteps -lt 1 -or $requestedSteps -gt 10000) {
            throw "Invalid steps for $($case.id): $requestedSteps"
        }
        $graph.$schedulerNode.inputs.steps = $requestedSteps
    }
    if ($case.aspect_ratio) { $graph.$resolutionNode.inputs.aspect_ratio = [string]$case.aspect_ratio }
    if ($case.megapixels) { $graph.$resolutionNode.inputs.megapixels = [double]$case.megapixels }
    if ($case.multiple) { $graph.$resolutionNode.inputs.multiple = [int]$case.multiple }
    if ($case.first_frame_file) {
        $firstFrameNodeId = "codex_first_frame"
        $graph | Add-Member -NotePropertyName $firstFrameNodeId -NotePropertyValue ([pscustomobject]@{
            class_type = "LoadImage"
            inputs = [pscustomobject]@{ image = [string]$case.first_frame_file }
        }) -Force
        $graph.$videoNode.inputs | Add-Member -NotePropertyName "first_frame" -NotePropertyValue @($firstFrameNodeId, 0) -Force
    }
    if ($case.last_frame_file) {
        $lastFrameNodeId = "codex_last_frame"
        $graph | Add-Member -NotePropertyName $lastFrameNodeId -NotePropertyValue ([pscustomobject]@{
            class_type = "LoadImage"
            inputs = [pscustomobject]@{ image = [string]$case.last_frame_file }
        }) -Force
        $graph.$videoNode.inputs | Add-Member -NotePropertyName "last_frame" -NotePropertyValue @($lastFrameNodeId, 0) -Force
    }

    if ($case.ref_image_files -or $case.ref_video_files -or $case.ref_audio_files) {
        if ($case.first_frame_file -or $case.last_frame_file) {
            throw "Ref2VA image references cannot be mixed with first/last-frame inputs in this baseline runner."
        }
        if ($case.ref_audio_files -and -not ($case.ref_image_files -or $case.ref_video_files)) {
            throw "H3 Ref2VA standalone audio must be accompanied by at least one reference image or video."
        }
        $audioVaeNode = $graph.PSObject.Properties |
            Where-Object { $_.Value.class_type -eq "VAELoader" -and $_.Value.inputs.vae_name -match "audio" } |
            Select-Object -First 1
        if (-not $audioVaeNode) { throw "Missing MiniMax H3 audio VAE loader required by Ref2VA." }
        $graph.$videoNode.class_type = "MiniMaxH3ReferenceToVideo"
        $graph.$videoNode.inputs | Add-Member -NotePropertyName "audio_vae" -NotePropertyValue @($audioVaeNode.Name, 0) -Force
        $refImageSize = if ($case.ref_image_size) { [string]$case.ref_image_size } else { "match" }
        $graph.$videoNode.inputs | Add-Member -NotePropertyName "ref_image_size" -NotePropertyValue $refImageSize -Force
        $refIndex = 0
        $refImageMap = [pscustomobject]@{}
        foreach ($refImageFile in @($case.ref_image_files | Where-Object { -not [string]::IsNullOrWhiteSpace([string]$_) })) {
            if ($refIndex -ge 9) { throw "H3 Ref2VA supports at most 9 reference images." }
            $refNodeId = "codex_ref_image_$refIndex"
            $graph | Add-Member -NotePropertyName $refNodeId -NotePropertyValue ([pscustomobject]@{
                class_type = "LoadImage"
                inputs = [pscustomobject]@{ image = [string]$refImageFile }
            }) -Force
            $refImageMap | Add-Member -NotePropertyName "ref_image_$refIndex" -NotePropertyValue @($refNodeId, 0) -Force
            $refIndex++
        }
        if ($refIndex -gt 0) {
            $graph.$videoNode.inputs | Add-Member -NotePropertyName "ref_images" -NotePropertyValue $refImageMap -Force
        }

        $refVideoIndex = 0
        $refVideoMap = [pscustomobject]@{}
        $refVideoAudioMap = [pscustomobject]@{}
        foreach ($refVideoFile in @($case.ref_video_files | Where-Object { -not [string]::IsNullOrWhiteSpace([string]$_) })) {
            if ($refVideoIndex -ge 3) { throw "H3 Ref2VA supports at most 3 reference videos." }
            $loadVideoNodeId = "codex_ref_video_$refVideoIndex"
            $componentsNodeId = "codex_ref_components_$refVideoIndex"
            $graph | Add-Member -NotePropertyName $loadVideoNodeId -NotePropertyValue ([pscustomobject]@{
                class_type = "LoadVideo"
                inputs = [pscustomobject]@{ file = [string]$refVideoFile }
            }) -Force
            $graph | Add-Member -NotePropertyName $componentsNodeId -NotePropertyValue ([pscustomobject]@{
                class_type = "GetVideoComponents"
                inputs = [pscustomobject]@{ video = @($loadVideoNodeId, 0) }
            }) -Force
            $refVideoMap | Add-Member -NotePropertyName "ref_video_$refVideoIndex" -NotePropertyValue @($componentsNodeId, 0) -Force
            if ($case.use_ref_video_audio) {
                $refVideoAudioMap | Add-Member -NotePropertyName "ref_video_audio_$refVideoIndex" -NotePropertyValue @($componentsNodeId, 1) -Force
            }
            $refVideoIndex++
        }
        if ($refVideoIndex -gt 0) {
            $graph.$videoNode.inputs | Add-Member -NotePropertyName "ref_videos" -NotePropertyValue $refVideoMap -Force
            if ($case.use_ref_video_audio) {
                $graph.$videoNode.inputs | Add-Member -NotePropertyName "ref_video_audios" -NotePropertyValue $refVideoAudioMap -Force
            }
        }

        $refAudioIndex = 0
        $refAudioMap = [pscustomobject]@{}
        foreach ($refAudioFile in @($case.ref_audio_files | Where-Object { -not [string]::IsNullOrWhiteSpace([string]$_) })) {
            if ($refAudioIndex -ge 3) { throw "H3 Ref2VA supports at most 3 standalone reference audio files." }
            $loadAudioNodeId = "codex_ref_audio_$refAudioIndex"
            $graph | Add-Member -NotePropertyName $loadAudioNodeId -NotePropertyValue ([pscustomobject]@{
                class_type = "LoadAudio"
                inputs = [pscustomobject]@{ audio = [string]$refAudioFile }
            }) -Force
            $refAudioMap | Add-Member -NotePropertyName "ref_audio_$refAudioIndex" -NotePropertyValue @($loadAudioNodeId, 0) -Force
            $refAudioIndex++
        }
        if ($refAudioIndex -gt 0) {
            $graph.$videoNode.inputs | Add-Member -NotePropertyName "ref_audios" -NotePropertyValue $refAudioMap -Force
        }
    }

    $effectiveInputMode = if ($case.ref_image_files -or $case.ref_video_files -or $case.ref_audio_files) {
        "Ref2VA"
    } elseif ($case.first_frame_file -and $case.last_frame_file) {
        "FL2VA"
    } elseif ($case.first_frame_file) {
        "I2VA"
    } elseif ($case.last_frame_file) {
        "L2VA"
    } else {
        "T2VA"
    }

    $payload = @{ prompt = $graph; client_id = "codex-h3-benchmark" } | ConvertTo-Json -Depth 40 -Compress
    $stopwatch = [System.Diagnostics.Stopwatch]::StartNew()
    $response = Invoke-RestMethod "$server/prompt" -Method Post -ContentType "application/json" -Body $payload
    if ($response.node_errors.PSObject.Properties.Count -gt 0) { throw "Node validation failed for $($case.id)" }

    $peakVramMiB = 0
    do {
        Start-Sleep -Seconds 5
        $used = [int]((nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | Select-Object -First 1).Trim())
        if ($used -gt $peakVramMiB) { $peakVramMiB = $used }
        $entryResponse = Invoke-RestMethod "$server/history/$($response.prompt_id)"
        $entry = $entryResponse.PSObject.Properties.Value | Select-Object -First 1
    } while (-not $entry)

    $stopwatch.Stop()
    if ($entry.status.status_str -ne "success") { throw "Generation failed for $($case.id): $($entry.status.status_str)" }

    $media = $entry.outputs.PSObject.Properties.Value.images | Select-Object -First 1
    $source = Join-Path $ComfyOutputRoot (Join-Path $media.subfolder $media.filename)
    $destination = Join-Path $RunDirectory "$($case.id).mp4"
    Copy-Item -LiteralPath $source -Destination $destination -Force

    $results += [pscustomobject]@{
        id = $case.id
        category = $case.category
        format = $case.format
        comparison_group = $case.comparison_group
        action_complexity = $case.action_complexity
        aspect_ratio = $graph.$resolutionNode.inputs.aspect_ratio
        megapixels = $graph.$resolutionNode.inputs.megapixels
        inspection_mode = $case.inspection_mode
        input_mode = if ($case.input_mode) { $case.input_mode } else { $effectiveInputMode }
        first_frame_file = $case.first_frame_file
        last_frame_file = $case.last_frame_file
        ref_image_files = $case.ref_image_files
        ref_video_files = $case.ref_video_files
        ref_audio_files = $case.ref_audio_files
        use_ref_video_audio = $case.use_ref_video_audio
        seed = [long]$case.seed
        duration_requested_s = [double]$manifest.duration
        steps = [int]$graph.$schedulerNode.inputs.steps
        sampler = [string]$graph.$samplerNode.inputs.sampler_name
        scheduler = [string]$graph.$schedulerNode.inputs.scheduler
        baseline_steps = if ($case.baseline_steps) { [int]$case.baseline_steps } else { $null }
        baseline_output = if ($case.baseline_output) { [string]$case.baseline_output } else { $null }
        prompt_id = $response.prompt_id
        elapsed_seconds = [math]::Round($stopwatch.Elapsed.TotalSeconds, 2)
        peak_vram_mib = $peakVramMiB
        output = $destination
        prompt = $case.prompt
    }
    $results | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $RunDirectory "results.json") -Encoding UTF8
    Write-Output ("COMPLETED {0} {1}s {2}MiB" -f $case.id, [math]::Round($stopwatch.Elapsed.TotalSeconds, 1), $peakVramMiB)
}

$results | ConvertTo-Json -Depth 8
