#!/bin/bash
# Installiert kind v0.33.0 im Codespace. Läuft einmal beim Anlegen.
set -e
case "$(uname -m)" in
  x86_64) A=amd64 ;;
  aarch64) A=arm64 ;;
esac
curl -fsSLo /tmp/kind "https://kind.sigs.k8s.io/dl/v0.33.0/kind-linux-$A"
chmod +x /tmp/kind
sudo mv /tmp/kind /usr/local/bin/kind
kind version
