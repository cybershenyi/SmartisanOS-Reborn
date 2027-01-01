#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
launcher=${1:?pass the upstream Launcher3 checkout path}
cfg="$launcher/src/com/android/launcher3/smartisan/config"
out=$(mktemp -d "${TMPDIR:-/tmp}/nuwa-layout.XXXXXXXX")
trap 'rm -f "$out/probe.jar"; rmdir "$out"' EXIT
kotlinc "$cfg"/Smartisan{LayoutConfig,LayoutGeometry,LayoutSelector,TrashDockLayout}.kt \
    "$here/Geometry.kt" "$here/CheckNuwa.kt" -include-runtime -d "$out/probe.jar"
java -jar "$out/probe.jar" "$launcher/assets/smartisan/layout/portrait"
