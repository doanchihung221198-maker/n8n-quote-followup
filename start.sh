#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
export N8N_USER_FOLDER="$(mktemp -d)" N8N_PORT=18019 N8N_LISTEN_ADDRESS=127.0.0.1 N8N_HOST=127.0.0.1 N8N_PROTOCOL=http N8N_RUNNERS_BROKER_PORT=18919 N8N_RUNNERS_BROKER_LISTEN_ADDRESS=127.0.0.1 N8N_DIAGNOSTICS_ENABLED=false N8N_VERSION_NOTIFICATIONS_ENABLED=false N8N_TEMPLATES_ENABLED=false N8N_PERSONALIZATION_ENABLED=false N8N_COMMUNITY_PACKAGES_ENABLED=false
trap 'rm -rf -- "$N8N_USER_FOLDER"' EXIT
n8n import:workflow --separate --input=workflows/
for i in 2; do n8n publish:workflow --id=LocalTrial19000$i; done
n8n start &
server=$!
trap 'kill "$server" 2>/dev/null || true; wait "$server" || true; rm -rf -- "$N8N_USER_FOLDER"' EXIT
for i in {1..100};do
 if curl -fs 'http://127.0.0.1:18019/healthz/readiness' >/dev/null; then sleep 3; python3 test.py; exit; fi
 sleep 1
done
exit 1
