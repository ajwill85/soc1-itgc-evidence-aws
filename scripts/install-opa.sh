#!/usr/bin/env bash
# Install the pinned OPA binary from the GitHub release and verify SHA-256.
#
# Pin verified 2026-12-03 against both of these, which match:
#   release asset digest for opa_linux_amd64_static at tag v1.23.0
#   the published file opa_linux_amd64_static.sha256 from that release
#
# https://github.com/open-policy-agent/opa/releases/tag/v1.23.0

set -euo pipefail

OPA_VERSION=1.23.0
OPA_SHA256=5a3fe2aee94c370a5cdf59acca2101e2a48ae17d2cf911d45f0af6cdd3fe4e6a
ASSET=opa_linux_amd64_static

if [[ "$(uname -s)" != "Linux" || "$(uname -m)" != "x86_64" ]]; then
  echo "install-opa.sh installs the linux/amd64 static binary only (got $(uname -s)/$(uname -m))." >&2
  exit 1
fi

dest="${OPA_INSTALL_DIR:-${HOME}/.local/bin}"
mkdir -p "${dest}"
tmp="$(mktemp -d)"
trap 'rm -rf "${tmp}"' EXIT

url="https://github.com/open-policy-agent/opa/releases/download/v${OPA_VERSION}/${ASSET}"
curl -fsSL -o "${tmp}/opa" "${url}"
echo "${OPA_SHA256}  ${tmp}/opa" | sha256sum -c -
install -m 0755 "${tmp}/opa" "${dest}/opa"
"${dest}/opa" version
