$ErrorActionPreference = "SilentlyContinue"

$sbxInstalled = $false
$sbxVersion = ""
$daemonStatus = "unavailable"
$localVirtReady = $false
$virtReason = ""
$arch = $env:PROCESSOR_ARCHITECTURE

if ((Get-Command sbx -ErrorAction SilentlyContinue)) {
    $sbxInstalled = $true
    $verOut = & sbx version 2>$null | Select-Object -First 1
    if ($verOut) {
        $sbxVersion = [string]$verOut
    }
    & sbx daemon status *> $null
    if ($LASTEXITCODE -eq 0) {
        $daemonStatus = "running"
    } else {
        $daemonStatus = "stopped"
    }
}

if ($IsLinux) {
    if ((Test-Path "/dev/kvm")) {
        $localVirtReady = $true
        $virtReason = "KVM device present"
    } else {
        $virtReason = "/dev/kvm not found"
    }
} elseif ($IsMacOS) {
    $macArch = (& uname -m 2>$null)
    if ($macArch -eq "arm64") {
        $localVirtReady = $true
        $virtReason = "Apple Silicon supported"
    } else {
        $virtReason = "Apple Silicon (arm64) required for local sandboxes"
    }
} else {
    # Windows 11 HypervisorPlatform check (gracefully handles non-elevated sessions)
    try {
        $whp = (Get-WindowsOptionalFeature -Online -FeatureName HypervisorPlatform -ErrorAction Stop)
        if ($whp -and $whp.State -eq "Enabled") {
            $localVirtReady = $true
            $virtReason = "Windows Hypervisor Platform enabled"
        } else {
            $virtReason = "Windows Hypervisor Platform is not enabled (Enable-WindowsOptionalFeature -Online -FeatureName HypervisorPlatform -All)"
        }
    } catch {
        $hvService = (Get-Service -Name "vmcompute" -ErrorAction SilentlyContinue)
        if ($hvService) {
            $localVirtReady = $true
            $virtReason = "Hypervisor compute service detected (run elevated to verify HypervisorPlatform feature)"
        } else {
            $virtReason = "Could not verify HypervisorPlatform without elevation"
        }
    }
}

$mode = "install_required"
if ($sbxInstalled -and $localVirtReady) {
    $mode = "local_and_cloud_capable"
} elseif ($sbxInstalled) {
    $mode = "cloud_only"
}

@{
    sbx_installed    = $sbxInstalled
    sbx_version      = $sbxVersion
    arch             = $arch
    local_virt_ready = $localVirtReady
    virt_reason      = $virtReason
    daemon_status    = $daemonStatus
    mode             = $mode
} | ConvertTo-Json -Compress
