#!/usr/bin/env bash
set -euo pipefail
PN_HOME="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PN_HOME"
sudo dnf install -y python3-pip ydotool grim jq || true
python3 -m pip install --user -r requirements-laptop.txt
[ -f config/secrets.env ] || cp config/secrets.env.example config/secrets.env
chmod 600 config/secrets.env
mkdir -p "$HOME/.config/systemd/user"
sed "s#__PN_HOME__#$PN_HOME#g" systemd/arundhati-hands.service > "$HOME/.config/systemd/user/arundhati-hands.service"
systemctl --user daemon-reload
systemctl --user enable --now arundhati-hands.service
sleep 2
systemctl --user status arundhati-hands.service --no-pager | head -5
echo "Set the same HANDS_TOKEN in config/secrets.env on the laptop and on the phone."
echo "Test from the phone: curl -H \"Authorization: Bearer \$HANDS_TOKEN\" http://fedora:7800/status"
