$htmlFiles = Get-ChildItem -Path c:\GenAI -Filter *.html

foreach ($file in $htmlFiles) {
    $content = Get-Content $file.FullName -Raw
    $original = $content

    # Replace each scryfall API URL with local images/ path
    # Pattern: https://api.scryfall.com/cards/named?fuzzy=FUZZY&format=image&version=normal
    $content = [regex]::Replace($content,
        "https://api\.scryfall\.com/cards/named\?fuzzy=([^&]+)&format=image&version=normal",
        {
            param($m)
            $fuzzy = $m.Groups[1].Value
            $fileName = $fuzzy -replace "\+", " "
            "images/$fileName.jpg"
        }
    )

    if ($content -ne $original) {
        Set-Content -Path $file.FullName -Value $content -NoNewline -Encoding UTF8
        Write-Host "Updated: $($file.Name)"
    } else {
        Write-Host "No change: $($file.Name)"
    }
}

Write-Host "Done."
