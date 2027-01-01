# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
#
# Runs inside Windows Sandbox, started by tests/live/codex_isolated.py (H-41,
# decision 16). C:\codexin holds the wheel and the test code, read-only;
# C:\codexout is the one folder of the host it can write. Python, Git, node
# and Codex are downloaded here, each at a pinned version and checked.
#
#   setup   download and install them
#   login   the owner signs in to Codex with a one-time code
#   play    the scenarios, through agent.py; the report goes to C:\codexout
#   hands   a fixture project, and a window opened in it for a person
#   logout  sign out of Codex
param(
    [Parameter(Mandatory = $true)]
    [ValidateSet('setup', 'login', 'play', 'hands', 'logout')]
    [string]$Phase
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'

$tools = 'C:\codextools'
$said = "C:\codexout\$Phase.txt"

function Get-Checked([string]$Url, [string]$Sha256, [string]$Path) {
    # Windows' own curl: Invoke-WebRequest is slow in Windows PowerShell 5.1.
    & "$env:SystemRoot\System32\curl.exe" --fail --silent --show-error --location --output $Path $Url
    if ($LASTEXITCODE -ne 0) { throw "download failed ($LASTEXITCODE): $Url" }
    $got = (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash
    if ($got -ne $Sha256) { throw "checksum differs for ${Url}: $got" }
}

function Expand-Here([string]$Archive, [string]$Into) {
    New-Item -ItemType Directory -Path $Into -Force | Out-Null
    & "$env:SystemRoot\System32\tar.exe" -xf $Archive -C $Into
    if ($LASTEXITCODE -ne 0) { throw "could not unpack $Archive" }
}

function Install-Tool {
    New-Item -ItemType Directory -Path "$tools\get" -Force | Out-Null
    # python 3.12.10: the Python Software Foundation's NuGet package, whose
    # SHA-512 was compared with NuGet's catalog on 2026-12-31.
    Get-Checked 'https://api.nuget.org/v3-flatcontainer/python/3.12.10/python.3.12.10.nupkg' `
        '0eb85c2dfccccf1b17352de4c397f69194035b7d37149eacc16f1147d93de3b8' "$tools\get\python.zip"
    Expand-Here "$tools\get\python.zip" "$tools\python"
    # Git for Windows 2.56.1.2 and node 26.15.1: the checksums their own
    # release pages give, read 2026-12-31.
    Get-Checked 'https://github.com/git-for-windows/git/releases/download/v2.56.1.windows.2/PortableGit-2.56.1.2-64-bit.7z.exe' `
        '61c3b2828a05e801c8b0f70abfd6df3d8af8c25dfd117d96aadb28f6f326f391' "$tools\get\git.exe"
    $unpack = Start-Process -FilePath "$tools\get\git.exe" -ArgumentList '-y', "-o$tools\git" -Wait -PassThru
    if ($unpack.ExitCode -ne 0) { throw "Git did not unpack: exit $($unpack.ExitCode)" }
    Get-Checked 'https://nodejs.org/dist/v26.15.1/node-v26.15.1-win-x64.zip' `
        'd2547f11d5f9b9d227c73ae32ce7c47ea9acfdf1fe77421268909c5e0c37de1e' "$tools\get\node.zip"
    Expand-Here "$tools\get\node.zip" "$tools\node"

    $run = Get-Content -LiteralPath 'C:\codexin\run.json' -Raw -Encoding UTF8 | ConvertFrom-Json
    # A native program's error stream must not stop the script: Windows
    # PowerShell turns each of its lines into an error record.
    $ErrorActionPreference = 'Continue'
    & "$tools\node\node-v26.15.1-win-x64\npm.cmd" install --global --prefix "$tools\npm" "@openai/codex@$($run.codex)" 2>&1 |
        ForEach-Object { "$_" } | Add-Content -LiteralPath $said -Encoding UTF8
    if ($LASTEXITCODE -ne 0) { throw 'npm could not install Codex' }
    & "$tools\python\tools\python.exe" -m pip install --quiet --disable-pip-version-check $run.packages 2>&1 |
        ForEach-Object { "$_" } | Add-Content -LiteralPath $said -Encoding UTF8
    if ($LASTEXITCODE -ne 0) { throw 'pip could not install the packages' }
}

function Copy-Handed([string]$Into) {
    robocopy 'C:\codexin' $Into /E /NFL /NDL /NJH /NJS /NP /R:1 /W:1 | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "robocopy failed with exit code $LASTEXITCODE" }
}

$code = 2
try {
    Set-Content -LiteralPath $said -Value "$Phase, $(Get-Date -Format s)" -Encoding UTF8
    # Git is on PATH by its `cmd` folder alone, as its installer leaves it.
    $env:PATH = "$tools\python\tools;$tools\python\tools\Scripts;$tools\git\cmd;" +
        "$tools\node\node-v26.15.1-win-x64;$tools\npm;$env:PATH"
    $env:PYTHONUTF8 = '1'
    # A folder of its own for each command: nothing here is ever deleted.
    $work = "C:\codexwork\$Phase-$(Get-Date -Format HHmmss)"
    switch ($Phase) {
        'setup' {
            Install-Tool
            $code = 0
        }
        'login' {
            # A window of its own: the one this script runs in may not be shown.
            $signIn = Start-Process -FilePath "$tools\npm\codex.cmd" -ArgumentList 'login', '--device-auth' -Wait -PassThru
            $code = $signIn.ExitCode
        }
        'logout' {
            $ErrorActionPreference = 'Continue'
            & "$tools\npm\codex.cmd" logout
            $code = $LASTEXITCODE
        }
        default {
            Copy-Handed $work
            Set-Location -LiteralPath $work
            $run = Get-Content -LiteralPath "$work\run.json" -Raw -Encoding UTF8 | ConvertFrom-Json
            $given = @('tests/live/agent.py', '--agent', 'codex') + @($run.ids)
            if ($Phase -eq 'hands') { $given = @('tests/live/agent.py', '--agent', 'codex', '--fixture') }
            $ErrorActionPreference = 'Continue'
            & "$tools\python\tools\python.exe" @given 2>&1 | ForEach-Object { "$_" } |
                Tee-Object -Variable lines | Add-Content -LiteralPath $said -Encoding UTF8
            $code = $LASTEXITCODE
            $ErrorActionPreference = 'Stop'
            if ($Phase -eq 'play' -and (Test-Path -LiteralPath "$work\out\report.json")) {
                Copy-Item -LiteralPath "$work\out\report.json" -Destination 'C:\codexout\report.json'
            }
            if ($Phase -eq 'hands' -and $code -eq 0) {
                $env:PATH = "$work\fixture\venv\Scripts;$env:PATH"
                Start-Process -FilePath 'powershell.exe' -ArgumentList '-NoLogo', '-NoProfile', '-NoExit', `
                    '-ExecutionPolicy', 'Bypass' -WorkingDirectory "$work\fixture\p\project"
            }
        }
    }
} catch {
    Add-Content -LiteralPath $said -Value "codex_sandbox.ps1 failed: $_" -Encoding UTF8
    $code = 2
}
[System.IO.File]::WriteAllText("C:\codexout\$Phase.exit", "$code")
exit $code
