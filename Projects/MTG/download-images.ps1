$htmlFiles = Get-ChildItem -Path c:\GenAI -Filter *.html
$cardNames = @()
foreach ($file in $htmlFiles) {
    $content = Get-Content $file.FullName -Raw
    $ms = [regex]::Matches($content, "fuzzy=([^&]+)")
    foreach ($m in $ms) { $cardNames += $m.Groups[1].Value }
}
$cardNames = $cardNames | Sort-Object -Unique
Write-Host "Found $($cardNames.Count) unique cards"

$imgDir = "c:\GenAI\images"
if (-not (Test-Path $imgDir)) { New-Item -ItemType Directory -Path $imgDir | Out-Null }

$apiHeaders = @{
    "User-Agent" = "MTGPrimerSite/1.0"
    "Accept"     = "application/json"
}

$ok = 0; $skip = 0; $fail = 0

function Get-WithRetry {
    param($uri, $headers, $outFile)
    $attempts = 0
    while ($attempts -lt 5) {
        try {
            if ($outFile) {
                Invoke-WebRequest -Uri $uri -OutFile $outFile -UseBasicParsing -ErrorAction Stop
            } else {
                return Invoke-RestMethod -Uri $uri -Headers $headers -ErrorAction Stop
            }
            return $true
        } catch {
            if ($_.Exception.Message -match "429") {
                $wait = [math]::Pow(2, $attempts) * 5
                Write-Host "  Rate limited, waiting ${wait}s..."
                Start-Sleep -Seconds $wait
                $attempts++
            } else {
                throw
            }
        }
    }
    throw "Max retries exceeded"
}

foreach ($fuzzy in $cardNames) {
    $fileName = $fuzzy -replace "\+", " " -replace "[\/:*?<>|]", ""
    $outPath = "$imgDir\$fileName.jpg"

    if (Test-Path $outPath) {
        $skip++
        continue
    }

    try {
        $apiUrl = "https://api.scryfall.com/cards/named?fuzzy=$fuzzy"
        $card = Get-WithRetry -uri $apiUrl -headers $apiHeaders

        if ($card.image_uris) {
            $imgUrl = $card.image_uris.normal
        } elseif ($card.card_faces -and $card.card_faces[0].image_uris) {
            $imgUrl = $card.card_faces[0].image_uris.normal
        } else {
            Write-Host "NO-IMG: $fileName"
            $fail++
            continue
        }

        Get-WithRetry -uri $imgUrl -outFile $outPath | Out-Null
        $ok++
        Write-Host "OK: $fileName"
        Start-Sleep -Milliseconds 200
    } catch {
        $fail++
        Write-Host "FAIL: $fileName --- $($_.Exception.Message)"
    }
}

Write-Host ""
Write-Host "Done. OK=$ok  SKIP=$skip  FAIL=$fail"
