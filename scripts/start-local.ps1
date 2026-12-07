$ErrorActionPreference = 'Stop'
$projectPath = Split-Path $PSScriptRoot -Parent
$downloadsPath = Split-Path $projectPath -Parent
$runtimePath = Join-Path $downloadsPath 'challenge1_workspace\runtime'
$phpPath = Join-Path $runtimePath 'php\php.exe'
$mysqlPath = 'C:\Program Files\MySQL\MySQL Server 8.4\bin\mysqld.exe'
$mysqlDataPath = Join-Path $runtimePath 'mysql-data'
if (-not (Test-Path -LiteralPath $phpPath) -or -not (Test-Path -LiteralPath (Join-Path $projectPath 'config\local.php'))) {
    throw 'Local runtime/config missing. Follow README installation instructions.'
}
if (-not (Get-NetTCPConnection -LocalPort 3308 -State Listen -ErrorAction SilentlyContinue)) {
    if (-not (Test-Path -LiteralPath (Join-Path $mysqlDataPath 'auto.cnf'))) {
        throw 'Prepared MySQL data missing. This launcher never initializes or replaces an existing database.'
    }
    $mysqlArgs = @('--no-defaults', ('--basedir=' + (Split-Path (Split-Path $mysqlPath -Parent) -Parent)), ('--datadir=' + $mysqlDataPath), '--bind-address=127.0.0.1', '--port=3308', '--mysqlx=OFF', ('--log-error=' + (Join-Path $runtimePath 'mysql-error.log')))
    Start-Process -FilePath $mysqlPath -ArgumentList ($mysqlArgs | ForEach-Object { '"' + $_ + '"' }) -WindowStyle Hidden
    for ($attemptIndex = 0; $attemptIndex -lt 30; $attemptIndex++) {
        if (Get-NetTCPConnection -LocalPort 3308 -State Listen -ErrorAction SilentlyContinue) { break }
        Start-Sleep -Seconds 1
    }
    if (-not (Get-NetTCPConnection -LocalPort 3308 -State Listen -ErrorAction SilentlyContinue)) {
        throw 'MySQL did not start. Read runtime/mysql-error.log.'
    }
}
Write-Host 'Website: http://127.0.0.1:8088'
Write-Host 'Teacher/student demo passwords: 123456a@A'
if (Get-NetTCPConnection -LocalPort 8088 -State Listen -ErrorAction SilentlyContinue) {
    Write-Host 'Port 8088 is already serving. Check the website in your browser.'
    exit
}
Set-Location -LiteralPath $projectPath
& $phpPath -S 127.0.0.1:8088 -t public public/router.php
