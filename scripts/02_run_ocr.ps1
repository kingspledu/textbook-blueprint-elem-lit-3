param(
    [string]$ImageDir = "C:\Users\고보민\.gemini\antigravity\scratch\textbook-blueprint\assets\original_pages",
    [string]$OutFile = "C:\Users\고보민\.gemini\antigravity\scratch\textbook-blueprint\scripts\ocr_raw.json"
)

Add-Type -AssemblyName System.Runtime.WindowsRuntime
$null = [Windows.Storage.StorageFile, Windows.Storage, ContentType=WindowsRuntime]
$null = [Windows.Graphics.Imaging.BitmapDecoder, Windows.Graphics.Imaging, ContentType=WindowsRuntime]
$null = [Windows.Media.Ocr.OcrEngine, Windows.Foundation, ContentType=WindowsRuntime]
$null = [Windows.Globalization.Language, Windows.Globalization, ContentType=WindowsRuntime]

$asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {
    $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1'
})[0]

Function Await($WinRtTask, $ResultType) {
    $asTask = $asTaskGeneric.MakeGenericMethod($ResultType)
    $netTask = $asTask.Invoke($null, @($WinRtTask))
    $netTask.Wait(-1) | Out-Null
    $netTask.Result
}

$engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromLanguage([Windows.Globalization.Language]::new('en-US'))
if (-not $engine) {
    $engine = [Windows.Media.Ocr.OcrEngine]::TryCreateFromUserProfileLanguages()
}
$langTag = $engine.RecognizerLanguage.LanguageTag
Write-Host "Using Windows OCR engine: $langTag"

$files = Get-ChildItem -Path $ImageDir -Filter "page_*.jpg" | Sort-Object Name
Write-Host "Found $($files.Count) page images"

$sw = [System.Diagnostics.Stopwatch]::StartNew()
$results = New-Object System.Collections.ArrayList

$idx = 0
foreach ($f in $files) {
    $idx++
    try {
        $storageFile = Await ([Windows.Storage.StorageFile]::GetFileFromPathAsync($f.FullName)) ([Windows.Storage.StorageFile])
        $stream = Await ($storageFile.OpenAsync([Windows.Storage.FileAccessMode]::Read)) ([Windows.Storage.Streams.IRandomAccessStream])
        $decoder = Await ([Windows.Graphics.Imaging.BitmapDecoder]::CreateAsync($stream)) ([Windows.Graphics.Imaging.BitmapDecoder])
        $bitmap = Await ($decoder.GetSoftwareBitmapAsync()) ([Windows.Graphics.Imaging.SoftwareBitmap])
        $ocrRes = Await ($engine.RecognizeAsync($bitmap)) ([Windows.Media.Ocr.OcrResult])

        $wPx = $bitmap.PixelWidth
        $hPx = $bitmap.PixelHeight
        $linesOut = New-Object System.Collections.ArrayList

        foreach ($line in $ocrRes.Lines) {
            $minX = 1e9; $minY = 1e9; $maxX = -1.0; $maxY = -1.0
            foreach ($word in $line.Words) {
                $r = $word.BoundingRect
                if ($r.X -lt $minX) { $minX = $r.X }
                if ($r.Y -lt $minY) { $minY = $r.Y }
                if (($r.X + $r.Width) -gt $maxX) { $maxX = $r.X + $r.Width }
                if (($r.Y + $r.Height) -gt $maxY) { $maxY = $r.Y + $r.Height }
            }
            if ($maxX -lt 0) { $minX = 0; $minY = 0; $maxX = 0; $maxY = 0 }
            [void]$linesOut.Add([ordered]@{
                text = $line.Text
                x = [Math]::Round($minX, 1)
                y = [Math]::Round($minY, 1)
                w = [Math]::Round($maxX - $minX, 1)
                h = [Math]::Round($maxY - $minY, 1)
            })
        }

        [void]$results.Add([ordered]@{
            pdf_page = $idx
            file_name = $f.Name
            pixel_width = $wPx
            pixel_height = $hPx
            ocr_engine = "Windows.Media.Ocr ($langTag)"
            line_count = $linesOut.Count
            lines = $linesOut
        })

        $stream.Dispose()
        $bitmap.Dispose()
    } catch {
        Write-Host "ERROR on $($f.Name): $_"
        [void]$results.Add([ordered]@{
            pdf_page = $idx
            file_name = $f.Name
            error = "$_"
            line_count = 0
            lines = @()
        })
    }

    if ($idx % 32 -eq 0 -or $idx -eq $files.Count) {
        Write-Host ("OCR progress: {0}/{1} pages ({2:F1}s)" -f $idx, $files.Count, $sw.Elapsed.TotalSeconds)
    }
}

$json = $results | ConvertTo-Json -Depth 6 -Compress
[System.IO.File]::WriteAllText($OutFile, $json, [System.Text.UTF8Encoding]::new($false))
Write-Host ("Done! Saved {0} ({1:F1}s)" -f $OutFile, $sw.Elapsed.TotalSeconds)
