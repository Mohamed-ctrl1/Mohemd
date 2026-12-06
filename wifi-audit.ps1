# Wi-Fi Slowdown Audit — run in PowerShell as Administrator
# Mohamed Otman

$ErrorActionPreference = "SilentlyContinue"
Write-Host "`n=========== WI-FI SLOWDOWN AUDIT ===========`n" -ForegroundColor Cyan

# ---------- 1. ROUTER + LINK QUALITY ----------
$gw = (Get-NetIPConfiguration | Where-Object {$_.IPv4DefaultGateway}).IPv4DefaultGateway.NextHop | Select-Object -First 1
Write-Host "[1] ROUTER: $gw" -ForegroundColor Yellow

$r = Test-Connection $gw -Count 25 -ErrorAction SilentlyContinue
if ($r) {
    $lat  = ($r | Measure-Object -Property Latency -Average).Average
    $max  = ($r | Measure-Object -Property Latency -Maximum).Maximum
    $jit  = [math]::Round(($r | Measure-Object -Property Latency -StandardDeviation).StandardDeviation, 1)
    $loss = [math]::Round((25 - $r.Count) / 25 * 100, 1)
    Write-Host ("    avg {0:N1} ms | max {1} ms | jitter {2} ms | loss {3}%" -f $lat,$max,$jit,$loss)
    if ($lat -gt 10)  { Write-Host "    >> PROBLEM: weak Wi-Fi link to router" -ForegroundColor Red }
    if ($loss -gt 0)  { Write-Host "    >> PROBLEM: packet loss = interference" -ForegroundColor Red }
    if ($jit -gt 15)  { Write-Host "    >> PROBLEM: unstable link (high jitter)" -ForegroundColor Red }
}

# ---------- 2. INTERNET + DNS ----------
Write-Host "`n[2] INTERNET" -ForegroundColor Yellow
$n = Test-Connection 8.8.8.8 -Count 25 -ErrorAction SilentlyContinue
if ($n) {
    $nlat = ($n | Measure-Object -Property Latency -Average).Average
    Write-Host ("    avg {0:N1} ms to 8.8.8.8" -f $nlat)
    if ($nlat -gt 60) { Write-Host "    >> PROBLEM: slow ISP uplink" -ForegroundColor Red }
}
$dns = (Measure-Command { Resolve-DnsName google.com -DnsOnly }).TotalMilliseconds
Write-Host ("    DNS lookup: {0:N0} ms" -f $dns)
if ($dns -gt 100) { Write-Host "    >> PROBLEM: slow DNS -> switch to 1.1.1.1" -ForegroundColor Red }
Write-Host "    DNS servers in use:"
Get-DnsClientServerAddress -AddressFamily IPv4 | Where-Object {$_.ServerAddresses} |
    ForEach-Object { Write-Host "      $($_.InterfaceAlias): $($_.ServerAddresses -join ', ')" }

# ---------- 3. WI-FI RADIO ----------
Write-Host "`n[3] WI-FI RADIO" -ForegroundColor Yellow
$w = netsh wlan show interfaces
$w | Select-String "SSID|Signal|Radio type|Channel|Receive rate|Transmit rate|Band|Authentication" |
    ForEach-Object { Write-Host "    $($_.Line.Trim())" }

$sig = ($w | Select-String "^\s*Signal" ) -replace '.*:\s*','' -replace '%',''
$rx  = ($w | Select-String "Receive rate")  -replace '.*:\s*',''
$ch  = ($w | Select-String "^\s*Channel")   -replace '.*:\s*',''
$rad = ($w | Select-String "Radio type")    -replace '.*:\s*',''

if ($sig -and [int]$sig -lt 65)        { Write-Host "    >> PROBLEM: weak signal ($sig%) - move closer / reposition router" -ForegroundColor Red }
if ($rx  -and [double]$rx -lt 150)     { Write-Host "    >> PROBLEM: low link rate ($rx Mbps)" -ForegroundColor Red }
if ($ch  -and [int]$ch -le 14)         { Write-Host "    >> PROBLEM: on 2.4GHz (channel $ch) - switch to 5GHz" -ForegroundColor Red }
if ($rad -match '802.11(g|n)\b')       { Write-Host "    >> PROBLEM: old protocol ($rad) - no ac/ax" -ForegroundColor Red }

# ---------- 4. CHANNEL CONGESTION ----------
Write-Host "`n[4] NEIGHBOUR CONGESTION" -ForegroundColor Yellow
$nets = netsh wlan show networks mode=bssid
$chans = ($nets | Select-String "^\s*Channel") -replace '.*:\s*','' | ForEach-Object { [int]$_ }
$g24 = ($chans | Where-Object {$_ -le 14}).Count
$g5  = ($chans | Where-Object {$_ -gt 14}).Count
Write-Host "    networks on 2.4GHz: $g24   |   on 5GHz: $g5"
Write-Host "    busiest channels:"
$chans | Group-Object | Sort-Object Count -Descending | Select-Object -First 5 |
    ForEach-Object { Write-Host "      ch $($_.Name): $($_.Count) networks" }
if ($ch -and ($chans | Where-Object {$_ -eq [int]$ch}).Count -gt 2) {
    Write-Host "    >> PROBLEM: your channel ($ch) is shared with $(($chans|?{$_ -eq [int]$ch}).Count) networks" -ForegroundColor Red
}

# ---------- 5. BANDWIDTH HOGS ----------
Write-Host "`n[5] TOP BANDWIDTH CONSUMERS (live, 5s sample)" -ForegroundColor Yellow
$conns = Get-NetTCPConnection -State Established |
    Where-Object { $_.RemoteAddress -notmatch '^(127\.|::1|0\.0\.0\.0)' } |
    Group-Object OwningProcess
$rows = foreach ($c in $conns) {
    $p = Get-Process -Id $c.Name -ErrorAction SilentlyContinue
    if ($p) { [pscustomobject]@{ Process = $p.ProcessName; Connections = $c.Count } }
}
$rows | Sort-Object Connections -Descending | Select-Object -First 12 | Format-Table -AutoSize

# ---------- 6. DEVICES ON THE NETWORK ----------
Write-Host "`n[6] DEVICES SHARING YOUR WI-FI" -ForegroundColor Yellow
$prefix = $gw -replace '\.\d+$',''
1..254 | ForEach-Object -ThrottleLimit 100 -Parallel {
    $ip = "$using:prefix.$_"
    if (Test-Connection $ip -Count 1 -TimeoutSeconds 1 -Quiet) { $ip }
} | Sort-Object { [int]($_ -split '\.')[-1] } | ForEach-Object {
    $mac = (Get-NetNeighbor -IPAddress $_ -ErrorAction SilentlyContinue).LinkLayerAddress
    Write-Host "    $_   $mac"
}
Write-Host "    >> more devices = less bandwidth each. Unknown MAC = someone on your Wi-Fi" -ForegroundColor DarkYellow

# ---------- 7. ROUTE TO INTERNET ----------
Write-Host "`n[7] ROUTE (find the slow hop)" -ForegroundColor Yellow
tracert -d -h 10 -w 800 8.8.8.8 | Select-Object -Skip 3 | ForEach-Object { Write-Host "    $_" }

# ---------- 8. ADAPTER HEALTH ----------
Write-Host "`n[8] ADAPTER ERRORS" -ForegroundColor Yellow
Get-NetAdapterStatistics | Select-Object Name, ReceivedDiscardedPackets, OutboundDiscardedPackets,
    ReceivedPacketErrors, OutboundPacketErrors | Format-Table -AutoSize
Write-Host "    >> any non-zero error/discard count = driver or interference problem" -ForegroundColor DarkYellow

Write-Host "`n[9] POWER SAVING ON ADAPTER" -ForegroundColor Yellow
Get-NetAdapter -Physical | Where-Object {$_.Status -eq 'Up'} | ForEach-Object {
    $ps = Get-NetAdapterPowerManagement -Name $_.Name -ErrorAction SilentlyContinue
    if ($ps) { Write-Host "    $($_.Name): SelectiveSuspend=$($ps.SelectiveSuspend)  WakeOnMagicPacket=$($ps.WakeOnMagicPacket)" }
}
Write-Host "    >> power saving ON throttles Wi-Fi - turn it off in Device Manager" -ForegroundColor DarkYellow

Write-Host "`n=========== END OF AUDIT ===========`n" -ForegroundColor Cyan
