# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
#
# Runs inside Windows Sandbox, started by tests/isolated/run.py (H-27,
# decision 29). The working tree is mapped read-only at C:\rigin, with this
# machine's Python at C:\rigpy and Git at C:\riggit; C:\rigout is the one
# folder it can write, and receives the tests' output and exit code.
#
# It copies the tree onto the sandbox's own disk and runs the tests there, so
# nothing a test writes can reach the host.
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$work = 'C:\rigwork'
$report = 'C:\rigout\pytest.txt'
$code = 2
try {
    New-Item -ItemType Directory -Path $work | Out-Null
    robocopy 'C:\rigin' $work /E /NFL /NDL /NJH /NJS /NP /R:1 /W:1 | Out-Null
    if ($LASTEXITCODE -ge 8) { throw "robocopy failed with exit code $LASTEXITCODE" }

    $env:PATH = "C:\rigpy;C:\rigpy\Scripts;C:\riggit\cmd;C:\rigsc;$env:PATH"
    $env:PYTHONPATH = "$work\core"
    $env:PYTEST_DISABLE_PLUGIN_AUTOLOAD = '1'
    $env:PYTHONDONTWRITEBYTECODE = '1'
    $env:PYTHONUTF8 = '1'

    $pytestArgs = @(Get-Content -LiteralPath "$work\.isolated-args.txt" -Encoding UTF8 |
        Where-Object { $_ -ne '' })

    Set-Location -LiteralPath $work
    # A native program's error stream must not stop the script: Windows
    # PowerShell turns each of its lines into an error record.
    $ErrorActionPreference = 'Continue'
    & 'C:\rigpy\python.exe' -m pytest -q -p no:cacheprovider @pytestArgs 2>&1 |
        ForEach-Object { "$_" } | Out-File -LiteralPath $report -Encoding utf8
    $code = $LASTEXITCODE
    $ErrorActionPreference = 'Stop'
} catch {
    "sandbox_run.ps1 failed: $_" | Out-File -LiteralPath $report -Encoding utf8 -Append
    $code = 2
}
[System.IO.File]::WriteAllText('C:\rigout\exit.txt', "$code")
exit $code
