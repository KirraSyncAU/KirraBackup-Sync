#!/bin/bash
# Create a KirraBackup & Sync 0.3.8 LXC on a Proxmox host. Run ON
# the Proxmox host as root, from the KirraBackup-Sync folder:
#   bash lxc/create-proxmox-lxc.sh [CTID] [TEMPLATE] [STORAGE]
# Defaults: CTID 121, first debian-12 template found, local-lvm.
# Concept, idea and project management — Rasel Mahmud (founder).
# Developers: Ashi and Arizrah. Copyright: KirraSyncAU@gmail.com
set -euo pipefail

CTID="${1:-121}"
TEMPLATE="${2:-$(pveam list local | awk '/debian-12.*\.tar\./{print $1; exit}')}"
STORAGE="${3:-local-lvm}"

# 0.3.8 module split: app.py imports these sibling modules — pushing
# app.py alone crashes with ModuleNotFoundError: No module named
# 'engine'. Keep this list in step with manifest.json drop_in.replace.
APP_FILES="app.py engine.py dashboard.py help_images.py
kirrabackup_service.py agent_tokens.py agent_downloads.py migration.py
manifest.json VERSION config.example.json LICENSE COPYRIGHT.md"

for f in $APP_FILES assets/icon.svg lxc/install-in-lxc.sh; do
  [ -f "$f" ] || { echo "Missing $f — run from the KirraBackup-Sync folder (full clone)." >&2; exit 1; }
done

[ -n "$TEMPLATE" ] || { echo "No debian-12 template found. Run: pveam update && pveam download local debian-12-standard_12.7-1_amd64.tar.zst"; exit 1; }
pct status "$CTID" >/dev/null 2>&1 && { echo "CT $CTID already exists"; exit 1; }

pct create "$CTID" "$TEMPLATE" \
  --hostname kirrabackup \
  --cores 1 --memory 512 --swap 512 \
  --rootfs "$STORAGE:4" \
  --net0 name=eth0,bridge=vmbr0,ip=dhcp \
  --unprivileged 1 \
  --onboot 1 \
  --features nesting=0

pct start "$CTID"
for i in $(seq 1 30); do
  pct exec "$CTID" -- hostname -I 2>/dev/null | grep -q . && break
  sleep 2
done

pct exec "$CTID" -- mkdir -p /root/assets /root/lxc
for f in $APP_FILES; do pct push "$CTID" "$f" "/root/$f"; done
pct push "$CTID" assets/icon.svg /root/assets/icon.svg
[ -f config.json ] && pct push "$CTID" config.json /root/config.json
pct push "$CTID" lxc/install-in-lxc.sh /root/lxc/install-in-lxc.sh
pct exec "$CTID" -- bash -c 'cd /root && bash lxc/install-in-lxc.sh'

IP=$(pct exec "$CTID" -- hostname -I | awk '{print $1}')
echo "KirraBackup & Sync LXC $CTID ready: http://$IP:8766/"
