#!/bin/bash
# ==============================================================================
# Script đóng gói chuẩn trên Linux (hoặc chạy trực tiếp bằng python3 build_packages.py)
# ==============================================================================
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if command -v python3 >/dev/null 2>&1; then
    python3 build_packages.py
else
    python build_packages.py
fi
