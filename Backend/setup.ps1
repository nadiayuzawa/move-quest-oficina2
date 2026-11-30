$ErrorActionPreference = 'Stop'

$venvDirectory = Join-Path $PSScriptRoot 'venv'
$venvPython = Join-Path $venvDirectory 'Scripts\python.exe'
$requirements = Join-Path $PSScriptRoot 'requirements.txt'
$envFile = Join-Path $PSScriptRoot '.env'
$envTemplate = Join-Path $PSScriptRoot '.env.example'
$versionCheck = 'import sys; raise SystemExit(sys.version_info < (3, 11))'

function Test-UsablePython {
    param([string]$Executable)

    try {
        & $Executable -I -B -c $versionCheck *> $null
        return ($LASTEXITCODE -eq 0)
    }
    catch {
        return $false
    }
}

if (Test-Path -LiteralPath $venvDirectory) {
    $venvConfig = Join-Path $venvDirectory 'pyvenv.cfg'
    if (!(Test-Path -LiteralPath $venvConfig -PathType Leaf) -or
        !(Test-Path -LiteralPath $venvPython -PathType Leaf) -or
        !(Test-UsablePython $venvPython)) {
        throw 'Backend/venv existe, mas esta incompleto ou nao executa Python 3.11 ou superior. Revise a pasta antes de tentar novamente.'
    }
    Write-Host 'Reutilizando Backend/venv.'
}
else {
    $python = $null
    $candidates = Get-Command -Name python.exe, python3.exe, py.exe, 'python3.*.exe' -All -CommandType Application -ErrorAction SilentlyContinue
    foreach ($candidate in $candidates) {
        if (Test-UsablePython $candidate.Source) {
            $python = $candidate.Source
            break
        }
    }
    if (!$python) {
        throw 'Python 3.11 ou superior nao encontrado. Instale o Python ou confira se o executavel esta no PATH.'
    }

    Write-Host 'Criando Backend/venv.'
    & $python -I -B -m venv $venvDirectory
    if ($LASTEXITCODE -ne 0) { throw 'Falha ao criar Backend/venv.' }
}

Write-Host 'Instalando dependencias do backend.'
& $venvPython -I -B -m pip install -r $requirements
if ($LASTEXITCODE -ne 0) { throw 'Falha ao instalar as dependencias de requirements.txt.' }

if (!(Test-Path -LiteralPath $envFile)) {
    [IO.File]::Copy($envTemplate, $envFile)
    Write-Host 'Backend/.env criado a partir do modelo.'
}
else {
    Write-Host 'Backend/.env existente preservado.'
}

$envCheck = @'
import sys
from dotenv import dotenv_values

settings = dotenv_values(sys.argv[1], interpolate=False)
example = dotenv_values(sys.argv[2], interpolate=False)
required = ("SUPABASE_URL", "SUPABASE_KEY", "SUPABASE_SERVICE_ROLE_KEY")
for name in required:
    value = (settings.get(name) or "").strip()
    if not value or value == example.get(name):
        print(name)
'@
$missing = @($envCheck | & $venvPython -I -B - $envFile $envTemplate)
if ($LASTEXITCODE -ne 0) { throw 'Falha ao verificar as variaveis de Backend/.env.' }
if ($missing.Count) {
    Write-Host ('Preencha em Backend/.env: ' + ($missing -join ', '))
}
else {
    Write-Host 'Variaveis obrigatorias preenchidas em Backend/.env.'
}

Write-Host 'Ambiente local preparado. Depois de preencher o .env, inicie o backend com:'
Write-Host ("Set-Location -LiteralPath '{0}'" -f $PSScriptRoot.Replace("'", "''"))
Write-Host '.\venv\Scripts\python.exe -B -m uvicorn app.main:app --host 127.0.0.1 --port 8000'
