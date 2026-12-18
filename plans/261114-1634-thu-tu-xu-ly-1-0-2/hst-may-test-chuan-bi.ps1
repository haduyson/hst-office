# Chuẩn bị máy Windows 11 làm máy test/dựng cho HST Office (chạy bằng PowerShell "Run as administrator").
# Ví dụ: powershell -ExecutionPolicy Bypass -File hst-may-test-chuan-bi.ps1 -Ip 192.168.1.121
param([Parameter(Mandatory)][string]$Ip)
$ErrorActionPreference = 'Stop'
$pub = 'ssh-ed25519 AAAAC3NzaC1lZDI1NTE5AAAAIMwRCQewpvZgNDSEm8uyHI7hcsTW6E427V88bDaAvpeG hst-wintest'

# 1. Tài khoản test riêng "kiemtra" (quản trị). Mật khẩu do anh/chị tự nhập, không gửi cho ai.
if (-not (Get-LocalUser kiemtra -ErrorAction SilentlyContinue)) {
  $pw = Read-Host 'Đặt mật khẩu cho tài khoản kiemtra' -AsSecureString
  New-LocalUser kiemtra -Password $pw -PasswordNeverExpires -FullName 'HST kiểm thử' | Out-Null
}
Add-LocalGroupMember Administrators kiemtra -ErrorAction SilentlyContinue

# 2. OpenSSH Server, tự khởi động.
if ((Get-WindowsCapability -Online -Name OpenSSH.Server*).State -ne 'Installed') { Add-WindowsCapability -Online -Name OpenSSH.Server~~~~0.0.1.0 | Out-Null }
Set-Service sshd -StartupType Automatic; Start-Service sshd

# 3. Chỉ cho máy chủ dev đăng nhập bằng khoá (không dùng mật khẩu qua mạng).
$ak = 'C:\ProgramData\ssh\administrators_authorized_keys'
if (-not (Test-Path $ak) -or -not (Select-String -Path $ak -SimpleMatch $pub.Split(' ')[1] -Quiet)) { Add-Content $ak $pub }
icacls $ak /inheritance:r /grant 'Administrators:F' /grant 'SYSTEM:F' | Out-Null

# 4. Tường lửa: SSH chỉ từ mạng nội bộ 192.168.1.0/24; cho phép ping trong mạng nội bộ.
Get-NetFirewallRule -Name 'HST-SSH-LAN' -ErrorAction SilentlyContinue | Remove-NetFirewallRule
New-NetFirewallRule -Name 'HST-SSH-LAN' -DisplayName 'HST SSH (LAN)' -Protocol TCP -LocalPort 22 -RemoteAddress 192.168.1.0/24 -Action Allow -Profile Any | Out-Null
Get-NetFirewallRule -Name 'HST-PING-LAN' -ErrorAction SilentlyContinue | Remove-NetFirewallRule
New-NetFirewallRule -Name 'HST-PING-LAN' -DisplayName 'HST ping (LAN)' -Protocol ICMPv4 -IcmpType 8 -RemoteAddress 192.168.1.0/24 -Action Allow -Profile Any | Out-Null

# 5. Không ngủ, không tắt màn hình khi cắm điện.
powercfg /change standby-timeout-ac 0; powercfg /change monitor-timeout-ac 0; powercfg /change hibernate-timeout-ac 0

# 6. IP tĩnh (giữ gateway và DNS hiện tại).
$cfg = Get-NetIPConfiguration | Where-Object { $_.IPv4DefaultGateway } | Select-Object -First 1
$i = $cfg.InterfaceIndex; $gw = $cfg.IPv4DefaultGateway.NextHop; $dns = (Get-DnsClientServerAddress -InterfaceIndex $i -AddressFamily IPv4).ServerAddresses
if ($cfg.IPv4Address.IPAddress -ne $Ip) {
  Set-NetIPInterface -InterfaceIndex $i -Dhcp Disabled
  Get-NetIPAddress -InterfaceIndex $i -AddressFamily IPv4 | Remove-NetIPAddress -Confirm:$false
  Get-NetRoute -InterfaceIndex $i -DestinationPrefix '0.0.0.0/0' -ErrorAction SilentlyContinue | Remove-NetRoute -Confirm:$false
  New-NetIPAddress -InterfaceIndex $i -IPAddress $Ip -PrefixLength 24 -DefaultGateway $gw | Out-Null
  Set-DnsClientServerAddress -InterfaceIndex $i -ServerAddresses $dns
}

# 7. Thư mục làm việc.
New-Item -ItemType Directory -Force C:\hst-test | Out-Null
if (Test-Path D:\) { New-Item -ItemType Directory -Force D:\hst-test | Out-Null }

# 8. Thông tin gửi lại cho Claude (không có gì bí mật).
"Tên máy: $env:COMPUTERNAME   IP: $Ip"
"Khoá nhận dạng SSH (gửi dòng này cho Claude):"
ssh-keygen -lf C:\ProgramData\ssh\ssh_host_ed25519_key.pub
"Ổ đĩa:"; Get-PSDrive -PSProvider FileSystem | ForEach-Object { "  $($_.Name): trống $([math]::Round($_.Free/1GB)) GB" }
"CPU: $((Get-CimInstance Win32_Processor).NumberOfLogicalProcessors) luồng   RAM: $([math]::Round((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory/1GB)) GB"
