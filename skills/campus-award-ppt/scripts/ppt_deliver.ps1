param(
    [Parameter(Mandatory=$true)][ValidateSet("render", "deliver")][string]$Action,
    [Parameter(Mandatory=$true)][string]$InputPptx,
    [Parameter(Mandatory=$true)][string]$OutDir,
    [int]$Width = 1280,
    [int]$Height = 720
)
$ErrorActionPreference = "Stop"

New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
$tmpCopy = Join-Path $env:TEMP ("cappt_" + [guid]::NewGuid().ToString("N") + ".pptx")
Copy-Item -Path $InputPptx -Destination $tmpCopy -Force

$hadPP = (Get-Process POWERPNT -ErrorAction SilentlyContinue) -ne $null
$pp = New-Object -ComObject PowerPoint.Application
try {
    $pres = $pp.Presentations.Open($tmpCopy, $true, $false, $false)
    if ($Action -eq "render") {
        $pres.Export($OutDir, "PNG", $Width, $Height)
    } elseif ($Action -eq "deliver") {
        $baseName = [System.IO.Path]::GetFileNameWithoutExtension($InputPptx)
        $embedOut = Join-Path $OutDir ($baseName + "_嵌入字体.pptx")
        $imgDir   = Join-Path $OutDir ($baseName + "_2K图片集")
        if (Test-Path $imgDir) { Remove-Item $imgDir -Recurse -Force }
        New-Item -ItemType Directory -Force -Path $imgDir | Out-Null

        # 24 = ppSaveAsOpenXMLPresentation (.pptx), -1 = msoTrue (EmbedTrueTypeFonts)
        $pres.SaveAs($embedOut, 24, -1)
        $pres.Export($imgDir, "PNG", 2560, 1440)
        Write-Output "EMBEDDED_PPTX=$embedOut"
        Write-Output "IMG_DIR=$imgDir"
    }
    $pres.Close()
} finally {
    if (-not $hadPP -and $pp.Presentations.Count -eq 0) {
        $pp.Quit()
    }
    if (Test-Path $tmpCopy) { Remove-Item $tmpCopy -Force -ErrorAction SilentlyContinue }
}
Get-ChildItem $OutDir | Select-Object Name, Length
