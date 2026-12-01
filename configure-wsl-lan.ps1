#Requires -RunAsAdministrator
<# Run in WINDOWS PowerShell as Administrator, not in the Kali shell.
   Sets up WSL2 NAT forwarding for this project only. Run again after WSL restarts.
   Undo with -Remove. Defaults match this project's server-config.json.
#>
param(
    [string]$Distribution = 'Kali-Linux',
    [ValidateRange(1,65535)][int]$Port = 8000,
    [switch]$Remove
)
$ErrorActionPreference = 'Stop'
$ruleName = "CSC101-WSL-LAN-$Port"
if ($Remove) {
    & netsh.exe interface portproxy delete v4tov4 "listenport=$Port" 'listenaddress=0.0.0.0'
    Get-NetFirewallRule -Name $ruleName -ErrorAction SilentlyContinue | Remove-NetFirewallRule
    Write-Host "Removed CSC101 forwarding and firewall rule for port $Port."
    exit
}
$addressOutput = (& wsl.exe -d $Distribution -- hostname -I) -join ' '
if ($LASTEXITCODE -ne 0) { throw "Could not read the address of WSL distribution $Distribution. Run wsl --list --verbose to check its name." }
$wslAddress = ($addressOutput -split '\s+' | Where-Object { $_ -match '^\d{1,3}(\.\d{1,3}){3}$' } | Select-Object -First 1)
if (-not $wslAddress) { throw 'No WSL IPv4 address found. Start Kali and try again.' }
if ((Get-Service iphlpsvc).Status -ne 'Running') { Start-Service iphlpsvc }
# Add replaces an existing mapping for this listener, keeping reruns useful after WSL IP changes.
& netsh.exe interface portproxy add v4tov4 "listenport=$Port" 'listenaddress=0.0.0.0' "connectport=$Port" "connectaddress=$wslAddress"
if ($LASTEXITCODE -ne 0) { throw 'Could not configure port forwarding. Check administrator access and existing portproxy rules.' }
Get-NetFirewallRule -Name $ruleName -ErrorAction SilentlyContinue | Remove-NetFirewallRule
New-NetFirewallRule -Name $ruleName -DisplayName "CSC101 WSL LAN TCP $Port" -Direction Inbound -Action Allow -Protocol TCP -LocalPort $Port -RemoteAddress LocalSubnet -Profile Any | Out-Null
Write-Host "Forwarding Windows TCP $Port to Kali $($wslAddress):$Port. LAN subnet firewall access enabled."
Write-Host 'Start ./start-lan.sh inside Kali, then share the Wi-Fi/Ethernet Windows address below (not a vEthernet/WSL/VPN address):'
Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notmatch '^(127\.|169\.254\.)' -and $_.InterfaceAlias -notmatch 'vEthernet|WSL|Loopback' } | ForEach-Object {
    Write-Host ("  {0}: http://{1}:{2}" -f $_.InterfaceAlias,$_.IPAddress,$Port)
}
Write-Host 'If several addresses appear, use the adapter on the same LAN as the participants.'
