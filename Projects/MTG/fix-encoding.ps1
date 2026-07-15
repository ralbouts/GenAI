# Reverses CP1252-misread corruption on UTF-8 files.
# Corruption path: original UTF-8 -> read as CP1252 -> written as UTF-8
# Fix path: read as UTF-8 -> encode to CP1252 (recovers original bytes) -> decode as UTF-8

$cp1252 = [System.Text.Encoding]::GetEncoding(1252)
$utf8   = New-Object System.Text.UTF8Encoding $false  # no BOM

$files = @(
    "c:\GenAI\index.html",
    "c:\GenAI\primer dhalsim.html",
    "c:\GenAI\primer eldrazi.html",
    "c:\GenAI\primer jurassic park dinos.html",
    "c:\GenAI\primer lathril.html",
    "c:\GenAI\primer omnath.html",
    "c:\GenAI\primer ruxa.html",
    "c:\GenAI\primer slivers.html",
    "c:\GenAI\primer syr konrad.html",
    "c:\GenAI\primer yurlok.html"
)

foreach ($path in $files) {
    $bytes = [System.IO.File]::ReadAllBytes($path)

    # Strip UTF-8 BOM if present (Set-Content -Encoding UTF8 adds one in PS5)
    if ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF) {
        $bytes = $bytes[3..($bytes.Length - 1)]
    }

    # Decode corrupted file as UTF-8
    $corrupted = $utf8.GetString($bytes)

    # Re-encode to CP1252 to recover the original byte sequence
    $originalBytes = $cp1252.GetBytes($corrupted)

    # Decode original bytes as UTF-8 to get clean text
    $fixed = $utf8.GetString($originalBytes)

    [System.IO.File]::WriteAllText($path, $fixed, $utf8)
    Write-Host "Fixed: $(Split-Path $path -Leaf)"
}

Write-Host "Done."
