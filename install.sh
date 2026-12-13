#!/bin/bash
# Controller Auto Power Off v2.1 | Developer: Heloisa Lima https://github.com/heloisatech
set -eu

DIR=/userdata/system/controller-auto-off
SERVICE=/userdata/system/services/ControllerAutoOff

command -v python3 >/dev/null
command -v bluetoothctl >/dev/null
command -v batocera-services >/dev/null
python3 -m py_compile "$DIR/controller-auto-off.py"

mkdir -p "$(dirname "$SERVICE")"
chmod +x "$DIR/controller-auto-off.py"

cat > "$SERVICE" <<'EOF'
#!/bin/bash
# Developer: Heloisa Lima https://github.com/heloisatech
DIR=/userdata/system/controller-auto-off

case "${1:-}" in
    start)
        python3 -u "$DIR/controller-auto-off.py" >> "$DIR/service.log" 2>&1 < /dev/null &
        ;;
    stop)
        read -r PID < "$DIR/monitor.lock" 2>/dev/null || exit 0
        case "$PID" in ''|*[!0-9]*) exit 0 ;; esac
        if [ "$PID" -gt 1 ] && [ -r "/proc/$PID/cmdline" ] &&
            tr '\000' '\n' < "/proc/$PID/cmdline" | grep -Fxq "$DIR/controller-auto-off.py"; then
            kill "$PID" 2>/dev/null || true
        fi
        ;;
esac
EOF

chmod +x "$SERVICE"
batocera-services enable ControllerAutoOff

# Do not edit custom.sh or interfere with RetroFlag.
if grep -q 'controller-auto-off.py' /userdata/system/custom.sh 2>/dev/null; then
    echo "WARNING: Remove the old Controller Auto Power Off block from custom.sh only."
fi

echo "Installation completed. Please reboot Batocera."
