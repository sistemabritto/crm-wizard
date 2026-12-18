# Windows 10+ x64, PowerShell 5.1+. irm https://raw.githubusercontent.com/sistemabritto/crm-wizard/main/britto-windows.ps1 | iex
$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$tmp = Join-Path ([IO.Path]::GetTempPath()) ('britto-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $tmp | Out-Null
try {
    # O 'python' da Microsoft Store é só um atalho que abre a loja; testamos se o Python roda de verdade.
    $pyCmd = $null; $pyArgs = @()
    foreach ($c in 'py -3', 'python', 'python3') {
        $parts = $c -split ' '
        $exe = $parts[0]; $a = @($parts | Select-Object -Skip 1)
        if (-not (Get-Command $exe -ErrorAction SilentlyContinue)) { continue }
        try { & $exe @a -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' 2>$null | Out-Null } catch { continue }
        if ($LASTEXITCODE -eq 0) { $pyCmd = $exe; $pyArgs = $a; break }
    }
    if (-not $pyCmd) { throw 'Falta o Python 3. Instale pelo python.org (marque "Add python.exe to PATH"), feche e abra o PowerShell e rode de novo.' }
    if ($env:BRITTO_TESTE -ne '1') {
        if (-not [Environment]::Is64BitOperatingSystem) { throw 'O OpenBot requer Windows x64.' }
        $release = Invoke-RestMethod 'https://api.github.com/repos/nightly-labs/openbot/releases/latest'
        $asset = $release.assets | Where-Object { $_.name -match '(?i)(x64|x86_64).*\.exe$' -and $_.digest -match '^sha256:[0-9a-f]{64}$' } | Select-Object -First 1
        if (-not $asset) { throw 'Instalador x64 com checksum não encontrado.' }
        $exe = Join-Path $tmp 'openbot.exe'
        Invoke-WebRequest -Uri $asset.browser_download_url -OutFile $exe
        if ((Get-FileHash $exe -Algorithm SHA256).Hash.ToLower() -ne $asset.digest.Substring(7)) { throw 'Checksum incorreto.' }
        $process = Start-Process -FilePath $exe -Wait -PassThru
        if ($process.ExitCode -ne 0) { throw "Instalador retornou erro $($process.ExitCode)." }
    }
    $local = if ($PSScriptRoot) { Join-Path $PSScriptRoot 'lib/instalador-portatil.py' } else { '' }
    if (-not $local -or -not (Test-Path $local)) {
        $local = Join-Path $tmp 'instalador-portatil.py'
        $ref = if ($env:BRITTO_REF) { $env:BRITTO_REF } else { 'main' }
        Invoke-WebRequest "https://raw.githubusercontent.com/sistemabritto/crm-wizard/$ref/lib/instalador-portatil.py" -OutFile $local
    }
    & $pyCmd @pyArgs $local
    if ($LASTEXITCODE -ne 0) { throw 'Não foi possível preparar as skills e o time.' }
} finally { Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue }
