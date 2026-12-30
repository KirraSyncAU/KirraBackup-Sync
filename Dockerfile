FROM python:3.12-alpine
# KirraBackup & Sync 0.3.8 — concept, idea and project management:
# Rasel Mahmud (founder). Developers: Ashi and Arizrah.
# Copyright contact: KirraSyncAU@gmail.com. MIT licence.
# rclone is the backup engine (credited upstream); openssh-client
# for rclone sftp remotes.
RUN apk add --no-cache rclone openssh-client \
 && adduser -D -h /app kirra
WORKDIR /app
# 0.3.8 module split: app.py imports these sibling modules — copying
# app.py alone crashes with ModuleNotFoundError: No module named
# 'engine'. Keep this list in step with manifest.json drop_in.replace.
COPY app.py engine.py dashboard.py help_images.py \
     kirrabackup_service.py agent_tokens.py agent_downloads.py migration.py \
     manifest.json VERSION config.example.json \
     LICENSE COPYRIGHT.md ./
COPY assets ./assets
# Config/state/agent tokens live in /app/data (a volume), so an image
# rebuild never loses jobs, state or tokens.
RUN mkdir -p /app/data && chown -R kirra:kirra /app
USER kirra
VOLUME ["/app/data"]
EXPOSE 8766
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s \
  CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8766/', timeout=4)" || exit 1
# Mount your source (read-only) and destination folders too, e.g.:
#   -v /path/to/source:/data/source:ro -v /path/to/backup:/data/backup
CMD ["python3", "app.py", "--config", "/app/data/config.json", "--port", "8766"]
