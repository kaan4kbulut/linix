# Linix-Computer PowerShell UTF-8 ve PATH Fabrika Profili
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$localBin = Join-Path $HOME ".local\bin"
if ((Test-Path $localBin) -and ($env:PATH -notlike "*$localBin*")) {
    $env:PATH = "$localBin;$env:PATH"
}
