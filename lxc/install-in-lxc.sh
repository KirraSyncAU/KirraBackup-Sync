#!/bin/bash
# Install KirraBackup & Sync 0.3.8 inside a Debian/Ubuntu LXC
# container. Run as root inside the container, from the
# KirraBackup-Sync folder:
#   bash lxc/install-in-lxc.sh
# Concept, idea and project management — Rasel Mahmud (founder).
# Developers: Ashi and Arizrah. Copyright: KirraSyncAU@gmail.com
set -euo pipefail

# 0.3.8 module split: app.py imports these sibling modules — copying
# app.py alone crashes with ModuleNotFoundError: No module named
# 'engine'. Keep this list in step with manifest.json drop_in.replace.
APP_FILES="app.py engine.py dashboard.py help_images.py
kirrabackup_service.py agent_tokens.py agent_downloads.py migration.py
manifest.json VERSION config.example.json LICENSE COPYRIGHT.md"

for f in $APP_FILES assets/icon.svg; do
  [ -f "$f" ] || { echo "Missing $f — run from the KirraBackup-Sync folder (full clone)." >&2; exit 1; }
done

apt-get update
apt-get install -y python3 rclone openssh-client

id kirra >/dev/null 2>&1 || useradd -m -s /usr/sbin/nologin kirra
mkdir -p /opt/kirrabackup/assets
# shellcheck disable=SC2086
cp $APP_FILES /opt/kirrabackup/
cp -r assets/. /opt/kirrabackup/assets/
# Existing config/state/agent tokens are kept on re-run (update);
# a config.json beside this script only seeds a fresh install.
if [ ! -f /opt/kirrabackup/config.json ]; then
  if [ -f config.json ]; then
    cp config.json /opt/kirrabackup/
  else
    cp config.example.json /opt/kirrabackup/config.json
  fi
fi
mkdir -p /home/kirra/.ssh
chown -R kirra:kirra /opt/kirrabackup /home/kirra/.ssh
chmod 700 /home/kirra/.ssh

cat > /etc/systemd/system/kirrabackup.service <<'UNIT'
[Unit]
Description=KirraBackup & Sync dashboard
After=network-online.target

[Service]
User=kirra
WorkingDirectory=/opt/kirrabackup
ExecStart=/usr/bin/python3 /opt/kirrabackup/app.py --port 8766
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
UNIT

systemctl daemon-reload
systemctl enable --now kirrabackup.service
echo "KirraBackup & Sync: http://$(hostname -I | awk '{print $1}'):8766/"
echo "Complete the first-run wizard, add an SSH key for user kirra"
echo "(/home/kirra/.ssh/id_ed25519) if you use SFTP remotes, then:"
echo "systemctl restart kirrabackup"
