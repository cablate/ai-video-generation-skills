param(
    [Parameter(Mandatory = $true)]
    [string]$PortableRoot,

    [switch]$IncludeRef2VA
)

if ($IncludeRef2VA) {
    $models += @{
        Relative = 'ComfyUI\models\diffusion_models\minimax_h3_ref2va_pruned_int8_convrot.safetensors'
        Bytes = 20970379616
        Sha256 = '9255f52b6677845ad238f20dfaafa94727053694127ab7f255c048f0f9365779'
    }
}

$ErrorActionPreference = 'Stop'

$models = @(
    @{ Relative = 'ComfyUI\models\diffusion_models\minimax_h3_fl2va_pruned_int8_convrot.safetensors'; Bytes = 20970379616; Sha256 = 'e889202c41dafb67b10d67b97f0d8541508036a6090af23425a5c2615d03c47a' },
    @{ Relative = 'ComfyUI\models\text_encoders\qwen3vl_32b_minimax_h3_nvfp4_awq.safetensors'; Bytes = 15687142551; Sha256 = '35a88d51044231fe332301d7a62aa81e3f2cba62febeb446e2c1e3e0ef76f2c6' },
    @{ Relative = 'ComfyUI\models\vae\minimax_h3_video_vae_fp16.safetensors'; Bytes = 5207808496; Sha256 = '7c1f131492e7eddacaac9069a61b81bdd39de5cc96561e677c5eab1cdce5e522' },
    @{ Relative = 'ComfyUI\models\vae\minimax_h3_audio_vae_fp32.safetensors'; Bytes = 605254808; Sha256 = '8e505d95dd1561d47abd43d4238fd40d9bb1ae9e147ed0a4cba778d76ae4db48' }
)

$results = foreach ($model in $models) {
    $path = Join-Path $PortableRoot $model.Relative
    if (-not (Test-Path -LiteralPath $path)) {
        [pscustomobject]@{ Path = $path; Exists = $false; SizeOK = $false; HashOK = $false; Bytes = 0; SHA256 = $null }
        continue
    }
    $item = Get-Item -LiteralPath $path
    $hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $path).Hash.ToLowerInvariant()
    [pscustomobject]@{
        Path = $path
        Exists = $true
        SizeOK = ($item.Length -eq $model.Bytes)
        HashOK = ($hash -eq $model.Sha256)
        Bytes = $item.Length
        SHA256 = $hash
    }
}

$results | Format-Table -AutoSize
if ($results.Where({ -not $_.Exists -or -not $_.SizeOK -or -not $_.HashOK }).Count -gt 0) {
    throw 'One or more MiniMax-H3 model files failed verification.'
}
$profile = if ($IncludeRef2VA) { 'core plus official Ref2VA' } else { 'core FL2VA' }
Write-Host "All MiniMax-H3 $profile model files passed size and SHA-256 verification." -ForegroundColor Green
