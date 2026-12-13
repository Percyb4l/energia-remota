# Rolling deployment for Windows: replace one healthy instance at a time.
param(
    [string]$Image = $(if ($env:IMAGE) { $env:IMAGE } else { "ghcr.io/percyb4l/energia-remota:latest" }),
    [string]$AppVersion = $(if ($env:APP_VERSION) { $env:APP_VERSION } else { "latest" }),
    [int]$WaitSeconds = 30
)

$ErrorActionPreference = "Stop"
$instances = @(
    @{ Name = "energia-1"; Port = 8081 },
    @{ Name = "energia-2"; Port = 8082 }
)

function Wait-Healthy {
    param([int]$Port, [string]$Name)
    for ($i = 1; $i -le $WaitSeconds; $i++) {
        try {
            $response = Invoke-WebRequest -Uri "http://127.0.0.1:$Port/health" -UseBasicParsing -TimeoutSec 2
            if ($response.StatusCode -eq 200) {
                Write-Host "[ok] $Name is healthy on :$Port"
                return
            }
        } catch {
            Start-Sleep -Seconds 1
        }
    }
    throw "[error] $Name failed health check on :$Port"
}

Write-Host "=== Rolling deployment ==="
Write-Host "Image:   $Image"
Write-Host "Version: $AppVersion"
Write-Host ""

# Prefer registry image when available; otherwise use the local build (e.g. :demo).
$ErrorActionPreference = "Continue"
docker pull $Image 2>$null | Out-Null
$pullOk = ($LASTEXITCODE -eq 0)
$ErrorActionPreference = "Stop"

if ($pullOk) {
    Write-Host "[ok] Pulled image from registry"
} else {
    $ErrorActionPreference = "Continue"
    docker image inspect $Image 1>$null 2>$null
    $hasLocal = ($LASTEXITCODE -eq 0)
    $ErrorActionPreference = "Stop"
    if (-not $hasLocal) {
        throw "Image '$Image' is not local and could not be pulled. Run docker build first."
    }
    Write-Host "[ok] Using local image (registry pull skipped/denied)"
}
Write-Host ""

foreach ($instance in $instances) {
    $name = $instance.Name
    $port = $instance.Port
    Write-Host "--- Updating $name (port $port) ---"

    docker rm -f $name 2>$null | Out-Null

    docker run -d `
        --name $name `
        -e "APP_VERSION=$AppVersion" `
        -e "INSTANCE_ID=$name" `
        -e "PORT=8080" `
        -p "${port}:8080" `
        --restart unless-stopped `
        $Image | Out-Null

    Wait-Healthy -Port $port -Name $name
    Invoke-RestMethod -Uri "http://127.0.0.1:$port/version" | ConvertTo-Json -Compress
    Write-Host ""
}

Write-Host "=== Rolling deployment finished ==="
Write-Host "energia-1:"; Invoke-RestMethod http://127.0.0.1:8081/version | ConvertTo-Json -Compress
Write-Host "energia-2:"; Invoke-RestMethod http://127.0.0.1:8082/version | ConvertTo-Json -Compress
