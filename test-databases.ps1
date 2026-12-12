$ErrorActionPreference = "Stop"

function Send-RespCommand {
    param(
        [Parameter(Mandatory = $true)][string]$HostName,
        [Parameter(Mandatory = $true)][int]$Port,
        [Parameter(Mandatory = $true)][string[]]$CommandArgs
    )

    $client = New-Object System.Net.Sockets.TcpClient
    try {
        $asyncResult = $client.BeginConnect($HostName, $Port, $null, $null)
        if (-not $asyncResult.AsyncWaitHandle.WaitOne(3000, $false)) {
            throw "Connection timeout to ${HostName}:${Port}"
        }
        $client.EndConnect($asyncResult)
        $client.ReceiveTimeout = 5000
        $client.SendTimeout = 5000

        $stream = $client.GetStream()
        $utf8 = [System.Text.Encoding]::UTF8

        # Build RESP Array frame without mutating shared state
        $parts = New-Object System.Collections.Generic.List[string]
        $parts.Add("*$($CommandArgs.Count)`r`n")
        foreach ($arg in $CommandArgs) {
            $byteCount = $utf8.GetByteCount($arg)
            $parts.Add("`$$byteCount`r`n$arg`r`n")
        }
        $payloadBytes = $utf8.GetBytes([string]::Join("", $parts))
        $stream.Write($payloadBytes, 0, $payloadBytes.Length)
        $stream.Flush()

        return Read-RespReply -Stream $stream -Encoding $utf8
    }
    finally {
        if ($null -ne $client) {
            $client.Close()
        }
    }
}

function Read-RespLine {
    param([System.IO.Stream]$Stream)
    $bytes = New-Object System.Collections.Generic.List[byte]
    while ($true) {
        $b = $Stream.ReadByte()
        if ($b -eq -1) {
            throw "Unexpected EOF while reading RESP line"
        }
        if ($b -eq 13) {
            $next = $Stream.ReadByte()
            if ($next -eq 10) {
                break
            }
            $bytes.Add([byte]$b)
            if ($next -ne -1) { $bytes.Add([byte]$next) }
        }
        else {
            $bytes.Add([byte]$b)
        }
    }
    return [System.Text.Encoding]::UTF8.GetString($bytes.ToArray())
}

function Read-RespReply {
    param(
        [System.IO.Stream]$Stream,
        [System.Text.Encoding]$Encoding
    )
    $prefixByte = $Stream.ReadByte()
    if ($prefixByte -eq -1) {
        throw "Empty response from server"
    }
    $prefix = [char]$prefixByte
    $line = Read-RespLine -Stream $Stream

    switch ($prefix) {
        '+' { return $line }
        '-' { throw "RESP Error: $line" }
        ':' { return [int64]$line }
        '$' {
            $len = [int]$line
            if ($len -lt 0) { return $null }
            $buffer = New-Object byte[] $len
            $offset = 0
            while ($offset -lt $len) {
                $read = $Stream.Read($buffer, $offset, ($len - $offset))
                if ($read -le 0) { throw "Unexpected EOF in bulk string" }
                $offset += $read
            }
            # Consume trailing CRLF
            [void]$Stream.ReadByte()
            [void]$Stream.ReadByte()
            return $Encoding.GetString($buffer)
        }
        '*' {
            $count = [int]$line
            if ($count -lt 0) { return $null }
            $items = New-Object System.Collections.Generic.List[object]
            for ($i = 0; $i -lt $count; $i++) {
                $items.Add((Read-RespReply -Stream $Stream -Encoding $Encoding))
            }
            return ,$items.ToArray()
        }
        default { throw "Unsupported RESP prefix: $prefix" }
    }
}

$totalTests = 0
$failedTests = New-Object System.Collections.Generic.List[string]

function Invoke-TestCase {
    param(
        [string]$Name,
        [scriptblock]$Assertion
    )
    $script:totalTests++
    try {
        & $Assertion
        Write-Host "[PASS] $Name" -ForegroundColor Green
    }
    catch {
        Write-Host "[FAIL] $Name -> $($_.Exception.Message)" -ForegroundColor Red
        $script:failedTests.Add("$Name : $($_.Exception.Message)")
    }
}

Write-Host "=== Running Valkey & DragonflyDB Verification Suite ===" -ForegroundColor Cyan

Invoke-TestCase "Docker daemon is reachable" {
    docker info *> $null
    if ($LASTEXITCODE -ne 0) { throw "docker info exited with $LASTEXITCODE" }
}

foreach ($svc in @(
    @{ Name = "valkey"; Port = 6379; VersionToken = "valkey_version:"; CheckAof = $true },
    @{ Name = "dragonfly"; Port = 6380; VersionToken = "dragonfly_version:"; CheckAof = $false }
)) {
    $containerName = $svc.Name
    $port = $svc.Port
    $token = $svc.VersionToken

    Invoke-TestCase "Container '$containerName' is running, healthy, and has unless-stopped policy" {
        $inspect = docker inspect --format "{{.State.Status}}|{{.State.Health.Status}}|{{.HostConfig.RestartPolicy.Name}}" $containerName 2>&1
        if ($LASTEXITCODE -ne 0) { throw "Container '$containerName' not found" }
        if ($inspect.Trim() -ne "running|healthy|unless-stopped") {
            throw "Expected 'running|healthy|unless-stopped', got '$inspect'"
        }
    }

    Invoke-TestCase "$containerName (127.0.0.1:$port) responds to PING with PONG" {
        $res = Send-RespCommand -HostName "127.0.0.1" -Port $port -CommandArgs @("PING")
        if ($res -ne "PONG") { throw "Expected PONG, got '$res'" }
    }

    Invoke-TestCase "$containerName (127.0.0.1:$port) INFO server exposes $token" {
        $info = Send-RespCommand -HostName "127.0.0.1" -Port $port -CommandArgs @("INFO", "server")
        if ($info -notmatch [regex]::Escape($token)) {
            throw "Missing '$token' in INFO server output"
        }
    }

    Invoke-TestCase "$containerName (127.0.0.1:$port) SET / GET / DEL and Unicode edge cases" {
        $key = "verify:${containerName}:key"
        $val = "Halo dari $containerName - UTF8 🚀 123"
        $setRes = Send-RespCommand -HostName "127.0.0.1" -Port $port -CommandArgs @("SET", $key, $val)
        if ($setRes -ne "OK") { throw "SET failed: $setRes" }

        $getRes = Send-RespCommand -HostName "127.0.0.1" -Port $port -CommandArgs @("GET", $key)
        if ($getRes -ne $val) { throw "GET mismatch: expected '$val', got '$getRes'" }

        $delRes = Send-RespCommand -HostName "127.0.0.1" -Port $port -CommandArgs @("DEL", $key)
        if ($delRes -ne 1) { throw "DEL expected 1, got '$delRes'" }

        $missingRes = Send-RespCommand -HostName "127.0.0.1" -Port $port -CommandArgs @("GET", $key)
        if ($null -ne $missingRes) { throw "Expected null for deleted key, got '$missingRes'" }

        $saveRes = Send-RespCommand -HostName "127.0.0.1" -Port $port -CommandArgs @("SAVE")
        if ($saveRes -ne "OK") { throw "SAVE snapshot failed on ${containerName}: $saveRes" }
    }

    if ($svc.CheckAof) {
        Invoke-TestCase "Valkey persistence (AOF appendonly) is enabled" {
            $cfg = Send-RespCommand -HostName "127.0.0.1" -Port $port -CommandArgs @("CONFIG", "GET", "appendonly")
            if ($cfg.Count -lt 2 -or $cfg[1] -ne "yes") {
                throw "Expected appendonly=yes, got '$($cfg -join ',')'"
            }
        }
    }
}

Invoke-TestCase "Port isolation between Valkey (6379) and DragonflyDB (6380)" {
    $isoKey = "verify:isolation:test"
    [void](Send-RespCommand -HostName "127.0.0.1" -Port 6379 -CommandArgs @("SET", $isoKey, "only-in-valkey"))
    try {
        $fromDragonfly = Send-RespCommand -HostName "127.0.0.1" -Port 6380 -CommandArgs @("GET", $isoKey)
        if ($null -ne $fromDragonfly) {
            throw "Key leaked to DragonflyDB: '$fromDragonfly'"
        }
    }
    finally {
        [void](Send-RespCommand -HostName "127.0.0.1" -Port 6379 -CommandArgs @("DEL", $isoKey))
    }
}

Write-Host "`nSummary: $($totalTests - $failedTests.Count)/$totalTests passed." -ForegroundColor Cyan
if ($failedTests.Count -gt 0) {
    exit 1
}
exit 0
