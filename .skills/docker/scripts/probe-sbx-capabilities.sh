#!/usr/bin/env bash
set -u

SBX_INSTALLED=false
SBX_VERSION=""
DAEMON_STATUS="unavailable"
LOCAL_VIRT_READY=false
VIRT_REASON=""
PLATFORM="$(uname -s 2>/dev/null || echo unknown)"
ARCH="$(uname -m 2>/dev/null || echo unknown)"

if command -v sbx >/dev/null 2>&1; then
    SBX_INSTALLED=true
    SBX_VERSION="$(sbx version 2>/dev/null | head -n 1 | tr -d '\r' | sed 's/"/\\"/g')"
    if sbx daemon status >/dev/null 2>&1; then
        DAEMON_STATUS="running"
    else
        DAEMON_STATUS="stopped"
    fi
fi

if [ "$PLATFORM" = "Darwin" ]; then
    if [ "$ARCH" = "arm64" ]; then
        LOCAL_VIRT_READY=true
        VIRT_REASON="Apple Silicon Virtualization.framework supported"
    else
        VIRT_REASON="macOS local sandboxes require Apple Silicon (arm64)"
    fi
elif [ "$PLATFORM" = "Linux" ]; then
    if [ -e /dev/kvm ]; then
        if [ -r /dev/kvm ] && [ -w /dev/kvm ]; then
            LOCAL_VIRT_READY=true
            VIRT_REASON="KVM device accessible"
        else
            VIRT_REASON="/dev/kvm exists but current user lacks rw access (add user to kvm group)"
        fi
    else
        VIRT_REASON="/dev/kvm missing (enable CPU virtualization / nested KVM)"
    fi
else
    VIRT_REASON="Unsupported POSIX platform for local probe: $PLATFORM"
fi

if [ "$SBX_INSTALLED" = "true" ] && [ "$LOCAL_VIRT_READY" = "true" ]; then
    MODE="local_and_cloud_capable"
elif [ "$SBX_INSTALLED" = "true" ]; then
    MODE="cloud_only"
else
    MODE="install_required"
fi

printf '{"sbx_installed":%s,"sbx_version":"%s","platform":"%s","arch":"%s","local_virt_ready":%s,"virt_reason":"%s","daemon_status":"%s","mode":"%s"}\n' \
    "$SBX_INSTALLED" "$SBX_VERSION" "$PLATFORM" "$ARCH" "$LOCAL_VIRT_READY" "$VIRT_REASON" "$DAEMON_STATUS" "$MODE"
