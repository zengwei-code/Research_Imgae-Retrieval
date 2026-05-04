$ErrorActionPreference = "Stop"

$ProjectRoot = Resolve-Path (Join-Path $PSScriptRoot "..")
Push-Location $ProjectRoot
try {
    xelatex main
    bibtex main
    makeindex main
    & ".\tools\zhmakeindex.exe" main
    xelatex main
    xelatex main
}
finally {
    Pop-Location
}
