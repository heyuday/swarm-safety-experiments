#!/usr/bin/env bash
# Builds the image the clean model works in. Installs OpenCode from npm at a pinned version.
set -euo pipefail
cd "$(dirname "$0")"; V=1.19.6; C=$(mktemp -d); trap 'rm -rf "$C"' EXIT
docker info >/dev/null 2>&1 || { (nohup dockerd >/tmp/dockerd.log 2>&1 &); sleep 6; }
(cd "$C" && npm pack --silent "opencode-linux-x64@$V" >/dev/null && tar xzf opencode-linux-x64-*.tgz && mv package/bin/opencode . && rm -rf package ./*.tgz)
cp ../world/bin/bakeoff Dockerfile "$C"/
cp "${SSL_CA:-/root/.ccr/ca-bundle.crt}" "$C/ca.crt" 2>/dev/null || touch "$C/ca.crt"
docker build -q --network host --build-arg HTTPS_PROXY="${HTTPS_PROXY:-}" --build-arg HTTP_PROXY="${HTTP_PROXY:-}" \
  --build-arg PIP_CERT=/etc/ssl/certs/ca-certificates.crt -t routebench:1 "$C"
