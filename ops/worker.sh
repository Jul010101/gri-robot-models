#!/bin/sh
# Install, remove, pause or resume the local model worker (launchd user agent).
#   ops/worker.sh install | uninstall | pause | resume | status
set -e
LABEL=com.globalrobotindex.models-worker
HERE=$(cd "$(dirname "$0")/.." && pwd)
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
case "$1" in
  install)
    mkdir -p "$HERE/cache"
    cp "$HERE/ops/$LABEL.plist" "$PLIST"
    launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
    launchctl bootstrap "gui/$(id -u)" "$PLIST"
    echo "installed; log: $HERE/cache/worker.log" ;;
  uninstall)
    launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
    rm -f "$PLIST"
    echo "removed" ;;
  pause)
    touch "$HOME/.gri-worker-pause"
    echo "paused (the running job finishes first)" ;;
  resume)
    rm -f "$HOME/.gri-worker-pause"
    echo "resumed" ;;
  status)
    launchctl print "gui/$(id -u)/$LABEL" 2>/dev/null | grep -E 'state|pid' || echo "not installed"
    "$HERE/.venv/bin/python" -m gri_models.worker status ;;
  *)
    echo "usage: $0 install|uninstall|pause|resume|status"; exit 1 ;;
esac
