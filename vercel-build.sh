#!/usr/bin/env bash

set -euo pipefail

GO_VERSION=1.27.5
HUGO_VERSION=0.161.1

build_tools=$(mktemp -d)
trap 'rm -rf "$build_tools"' EXIT

curl -fsSL --retry 2 "https://dl.google.com/go/go${GO_VERSION}.linux-amd64.tar.gz" -o "$build_tools/go.tar.gz"
tar -xzf "$build_tools/go.tar.gz" -C "$build_tools"

curl -fsSL --retry 2 "https://github.com/gohugoio/hugo/releases/download/v${HUGO_VERSION}/hugo_extended_${HUGO_VERSION}_linux-amd64.tar.gz" -o "$build_tools/hugo.tar.gz"
tar -xzf "$build_tools/hugo.tar.gz" -C "$build_tools" hugo

export PATH="$build_tools:$build_tools/go/bin:$PATH"

case "${VERCEL_ENV:-}" in
  production) export HUGO_PARAMS_VERCELTELEMETRY=true ;;
  preview) export HUGO_PARAMS_NOINDEX=true ;;
esac

npm ci --include=dev --no-audit
npm run build
npm test
