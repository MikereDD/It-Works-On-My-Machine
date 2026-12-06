# Enterprise Disrespect Engine v3.0.0
# Invoke normally; do not dot-source.

if ($MyInvocation.InvocationName -eq '.') {
    [Console]::Error.WriteLine(
        'Invoke ede.ps1 normally; do not dot-source it.'
    )
    return
}

& {
    $ErrorActionPreference = 'Stop'
    $PSNativeCommandUseErrorActionPreference = $false

    $entry = Join-Path $PSScriptRoot 'ede.py'

    if (-not (Test-Path -LiteralPath $entry -PathType Leaf)) {
        [Console]::Error.WriteLine(
            "EDE entry point not found: $entry"
        )
        exit 1
    }

    $python = Get-Command `
        python `
        -CommandType Application `
        -ErrorAction SilentlyContinue |
        Select-Object -First 1

    if ($null -eq $python) {
        [Console]::Error.WriteLine(
            'Python 3 is required to run EDE.'
        )
        exit 1
    }

    $savedEnvironment = @{}

    foreach ($name in @(
        'PYTHONUTF8',
        'PYTHONDONTWRITEBYTECODE'
    )) {
        $path = "Env:$name"

        $savedEnvironment[$name] = @{
            Exists = (Test-Path -LiteralPath $path)
            Value = [Environment]::GetEnvironmentVariable(
                $name, 'Process'
            )
        }
    }

    $code = 1

    try {
        $env:PYTHONUTF8 = '1'
        $env:PYTHONDONTWRITEBYTECODE = '1'

        & $python.Source -B $entry @args

        $code = $LASTEXITCODE
    }
    finally {
        foreach ($name in $savedEnvironment.Keys) {
            $saved = $savedEnvironment[$name]
            $path = "Env:$name"

            if ($saved.Exists) {
                Set-Item -LiteralPath $path -Value $saved.Value
            }
            else {
                Remove-Item -LiteralPath $path `
                    -ErrorAction SilentlyContinue
            }
        }
    }

    exit $code
} @args
