param(
    [Parameter(Mandatory = $true)]
    [string]$SourceVideo,
    [Parameter(Mandatory = $true)]
    [string]$VoiceoverWav,
    [Parameter(Mandatory = $true)]
    [string]$ApprovedTranscript,
    [Parameter(Mandatory = $true)]
    [string]$Output,
    [string]$WorkRoot = (Join-Path (Get-Location) 'voiceover-subtitle-work'),
    [string]$PythonExecutable = 'python',
    [string]$Ffmpeg = 'ffmpeg',
    [string]$TextNormalizationDependencyPath,
    [string]$OutputSize = '1080x1920',
    [double]$FrameRate = 24.0,
    [int]$VoiceDelayMs = 400,
    [double]$NativeBedVolume = 0.08,
    [double]$MinimumAsrSimilarity = 0.90,
    [switch]$RequireExactAsrMatch,
    [int]$CharsPerLine = 7,
    [ValidateSet('bottom', 'top')]
    [string]$SubtitlePlacement = 'bottom',
    [int]$SubtitleTopMargin = 180,
    [int]$SubtitleBottomMargin = 300,
    [string]$SummaryJson,
    [switch]$AllowModelDownload,
    [switch]$AllowAlignmentFallback
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$env:PYTHONUTF8 = '1'
$env:PYTHONIOENCODING = 'utf-8'
if (-not $AllowModelDownload) {
    $env:HF_HUB_OFFLINE = '1'
    $env:TRANSFORMERS_OFFLINE = '1'
}

function Resolve-ExecutablePath([string]$Value) {
    if (Test-Path -LiteralPath $Value) {
        return (Resolve-Path -LiteralPath $Value).Path
    }
    $command = Get-Command $Value -CommandType Application -ErrorAction Stop
    return $command.Source
}

function ConvertFrom-Rational([string]$Value) {
    if ($Value -match '^([0-9.]+)\/([0-9.]+)$') {
        return [double]$Matches[1] / [double]$Matches[2]
    }
    return [double]::Parse($Value, [Globalization.CultureInfo]::InvariantCulture)
}

$python = Resolve-ExecutablePath $PythonExecutable
$ffmpegPath = Resolve-ExecutablePath $Ffmpeg
$asrScript = Join-Path $PSScriptRoot 'transcribe-qwen3-asr.py'
$alignerScript = Join-Path $PSScriptRoot 'align-qwen3.py'
$asrQaScript = Join-Path $PSScriptRoot 'evaluate-asr-text.py'
$assScript = Join-Path $PSScriptRoot 'alignment-to-ass.py'
$validator = Join-Path $PSScriptRoot 'validate-video.py'

foreach ($requiredPath in @(
    $SourceVideo,
    $VoiceoverWav,
    $asrScript,
    $alignerScript,
    $asrQaScript,
    $assScript,
    $validator
)) {
    if (-not (Test-Path -LiteralPath $requiredPath)) {
        throw "Required path does not exist: $requiredPath"
    }
}
if ($TextNormalizationDependencyPath -and -not (Test-Path -LiteralPath $TextNormalizationDependencyPath)) {
    throw "Text-normalization dependency path does not exist: $TextNormalizationDependencyPath"
}
if ($FrameRate -le 0 -or $VoiceDelayMs -lt 0 -or $NativeBedVolume -lt 0 -or
    $SubtitleTopMargin -lt 0 -or $SubtitleBottomMargin -lt 0) {
    throw 'FrameRate must be positive; delay, bed volume, and subtitle margins must be non-negative.'
}
if ($OutputSize -notmatch '^(\d+)x(\d+)$') {
    throw 'OutputSize must use WIDTHxHEIGHT, for example 1080x1920.'
}
$outputWidth = [int]$Matches[1]
$outputHeight = [int]$Matches[2]

$resolvedSource = (Resolve-Path -LiteralPath $SourceVideo).Path
$resolvedVoice = (Resolve-Path -LiteralPath $VoiceoverWav).Path
$transcriptInputMode = 'literal_text'
if (Test-Path -LiteralPath $ApprovedTranscript -PathType Leaf) {
    $approvedText = (Get-Content -LiteralPath $ApprovedTranscript -Raw -Encoding UTF8).Trim()
    $transcriptInputMode = 'utf8_file'
} else {
    $approvedText = $ApprovedTranscript.Trim()
}
if ([string]::IsNullOrWhiteSpace($approvedText)) {
    throw 'Approved transcript must contain non-whitespace text.'
}
$resolvedOutput = [IO.Path]::GetFullPath($Output)
$resolvedWorkRoot = [IO.Path]::GetFullPath($WorkRoot)
foreach ($directory in @($resolvedWorkRoot, (Split-Path -Parent $resolvedOutput))) {
    if (-not (Test-Path -LiteralPath $directory)) {
        New-Item -ItemType Directory -Path $directory -Force | Out-Null
    }
}

$sourceValidation = Join-Path $resolvedWorkRoot 'source-validation.json'
$asrJson = Join-Path $resolvedWorkRoot 'asr.json'
$asrQaJson = Join-Path $resolvedWorkRoot 'asr-text-qa.json'
$alignmentJson = Join-Path $resolvedWorkRoot 'alignment.json'
$alignmentQaJson = Join-Path $resolvedWorkRoot 'alignment-qa.json'
$captionsAss = Join-Path $resolvedWorkRoot 'captions.ass'
$finalValidation = Join-Path $resolvedWorkRoot 'final-validation.json'
$contactSheet = Join-Path $resolvedWorkRoot 'contact.jpg'

& $python $validator $resolvedSource --json $sourceValidation
if ($LASTEXITCODE -ne 0) {
    throw "Source validation failed with exit code $LASTEXITCODE"
}
$sourceInfo = Get-Content -LiteralPath $sourceValidation -Raw -Encoding UTF8 | ConvertFrom-Json
$videoStream = $sourceInfo.streams | Where-Object { $_.type -eq 'video' } | Select-Object -First 1
$hasSourceAudio = [bool]($sourceInfo.streams | Where-Object { $_.type -eq 'audio' } | Select-Object -First 1)
if (-not $videoStream -or -not $videoStream.frames) {
    throw 'Source validation did not return a usable video frame count.'
}
$frameCount = [int]$videoStream.frames
$targetDuration = $frameCount / $FrameRate

& $python $asrScript $resolvedVoice `
    --model 'Qwen/Qwen3-ASR-0.6B-hf' `
    --language Chinese `
    --expected $approvedText `
    --json $asrJson
if ($LASTEXITCODE -ne 0) {
    throw "Qwen3-ASR failed with exit code $LASTEXITCODE"
}

$asrQaArguments = @(
    $asrQaScript,
    $asrJson,
    '--expected',
    $approvedText,
    '--output',
    $asrQaJson
)
if ($TextNormalizationDependencyPath) {
    $asrQaArguments += @('--dependency-path', [IO.Path]::GetFullPath($TextNormalizationDependencyPath))
}
& $python @asrQaArguments
if ($LASTEXITCODE -ne 0) {
    throw "ASR text QA failed with exit code $LASTEXITCODE"
}
$asrQa = Get-Content -LiteralPath $asrQaJson -Raw -Encoding UTF8 | ConvertFrom-Json
if ([double]$asrQa.chinese_script_normalized_similarity -lt $MinimumAsrSimilarity) {
    throw "ASR content gate failed: $($asrQa.chinese_script_normalized_similarity) < $MinimumAsrSimilarity"
}
if ($RequireExactAsrMatch -and -not [bool]$asrQa.chinese_script_normalized_exact_match) {
    throw 'ASR exact-content gate failed after Chinese-script normalization.'
}

& $python $alignerScript $resolvedVoice $approvedText `
    --language Chinese `
    --model 'Qwen/Qwen3-ForcedAligner-0.6B-hf' `
    --json $alignmentJson
if ($LASTEXITCODE -ne 0) {
    throw "Qwen3 ForcedAligner failed with exit code $LASTEXITCODE"
}

$delaySeconds = $VoiceDelayMs / 1000.0
& $python $assScript $alignmentJson $captionsAss `
    --size $OutputSize `
    --chars-per-line $CharsPerLine `
    --offset-seconds $delaySeconds `
    --font-size 72 `
    --placement $SubtitlePlacement `
    --margin-top $SubtitleTopMargin `
    --margin-bottom $SubtitleBottomMargin `
    --video-duration $targetDuration `
    --qa-json $alignmentQaJson
if ($LASTEXITCODE -ne 0) {
    throw "ASS generation or duration QA failed with exit code $LASTEXITCODE"
}
$alignmentQa = Get-Content -LiteralPath $alignmentQaJson -Raw -Encoding UTF8 | ConvertFrom-Json
if ($alignmentQa.pathological_forced_alignment -and -not $AllowAlignmentFallback) {
    throw 'Forced alignment was pathological. Review manually or rerun with -AllowAlignmentFallback.'
}

$invariant = [Globalization.CultureInfo]::InvariantCulture
$frameDuration = (1.0 / $FrameRate).ToString('0.000000000', $invariant)
$targetDurationText = $targetDuration.ToString('0.000000000', $invariant)
$frameRateText = $FrameRate.ToString('0.########', $invariant)
$bedVolumeText = $NativeBedVolume.ToString('0.########', $invariant)
$processingLimiter = [math]::Pow(10.0, -3.0 / 20.0).ToString('0.00000000', $invariant)
$audioDelay = "$VoiceDelayMs|$VoiceDelayMs"

if ($hasSourceAudio) {
    $bedFilter = "[0:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,volume=$bedVolumeText[bed]"
} else {
    $bedFilter = "anullsrc=r=48000:cl=stereo,atrim=duration=$targetDurationText,asetpts=N/SR/TB[bed]"
}
$filter = @"
[0:v]scale=$outputWidth`:$outputHeight`:force_original_aspect_ratio=increase:flags=lanczos,crop=$outputWidth`:$outputHeight,setsar=1,ass=captions.ass,tpad=stop_mode=clone:stop_duration=$frameDuration,fps=$frameRateText,setpts=N/($frameRateText*TB)[v];
$bedFilter;
[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0,adelay=$audioDelay,volume=1.0[voice];
[bed][voice]amix=inputs=2:duration=first:dropout_transition=0,loudnorm=I=-16:TP=-3:LRA=7,alimiter=limit=$processingLimiter`:level=false,atrim=duration=$targetDurationText,asetpts=N/SR/TB[a]
"@

Push-Location $resolvedWorkRoot
try {
    & $ffmpegPath `
        -hide_banner -y `
        -i $resolvedSource `
        -i $resolvedVoice `
        -filter_complex $filter `
        -map '[v]' `
        -map '[a]' `
        -c:v libx264 `
        -preset slow `
        -crf 15 `
        -profile:v high `
        -pix_fmt yuv420p `
        -r $frameRateText `
        -fps_mode cfr `
        -frames:v $frameCount `
        -c:a aac `
        -b:a 192k `
        -ar 48000 `
        -movflags +faststart `
        $resolvedOutput
    if ($LASTEXITCODE -ne 0) {
        throw "FFmpeg delivery render failed with exit code $LASTEXITCODE"
    }
} finally {
    Pop-Location
}

& $python $validator $resolvedOutput `
    --json $finalValidation `
    --contact-sheet $contactSheet `
    --samples 12
if ($LASTEXITCODE -ne 0) {
    throw "Final validation failed with exit code $LASTEXITCODE"
}
$finalInfo = Get-Content -LiteralPath $finalValidation -Raw -Encoding UTF8 | ConvertFrom-Json
$finalVideo = $finalInfo.streams | Where-Object { $_.type -eq 'video' } | Select-Object -First 1
$finalRate = ConvertFrom-Rational ([string]$finalVideo.average_rate)
if ([int]$finalVideo.frames -ne $frameCount -or [math]::Abs($finalRate - $FrameRate) -gt 0.000001) {
    throw "Final CFR gate failed: expected $frameCount frames at $FrameRate fps."
}

$summary = [pscustomobject]@{
    output = $resolvedOutput
    frame_count = $frameCount
    frame_rate = $FrameRate
    duration_seconds = $finalInfo.duration_s
    source_had_audio = $hasSourceAudio
    approved_transcript_input_mode = $transcriptInputMode
    asr_script_normalized_similarity = $asrQa.chinese_script_normalized_similarity
    asr_script_normalized_exact_match = [bool]$asrQa.chinese_script_normalized_exact_match
    require_exact_asr_match = [bool]$RequireExactAsrMatch
    alignment_mode = $alignmentQa.alignment_mode
    subtitle_placement = $SubtitlePlacement
    subtitle_top_margin = $SubtitleTopMargin
    subtitle_bottom_margin = $SubtitleBottomMargin
    audio_rms_dbfs = $finalInfo.audio_metrics.rms_dbfs
    audio_peak_dbfs = $finalInfo.audio_metrics.peak_dbfs
    validation = $finalValidation
    contact_sheet = $contactSheet
}
if ($SummaryJson) {
    $resolvedSummary = [IO.Path]::GetFullPath($SummaryJson)
    $summaryDirectory = Split-Path -Parent $resolvedSummary
    if (-not (Test-Path -LiteralPath $summaryDirectory)) {
        New-Item -ItemType Directory -Path $summaryDirectory -Force | Out-Null
    }
    $summary | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $resolvedSummary -Encoding UTF8
}
$summary | ConvertTo-Json -Depth 5
