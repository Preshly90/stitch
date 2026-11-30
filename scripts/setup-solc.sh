#!/usr/bin/env bash
# Download a stock solc 0.8.20 binary and expose it as `ssolc` for sforge.
# Needed only if your machine has sforge but no solc/ssolc on PATH.
# Run from the repo root:  bash scripts/setup-solc.sh
set -euo pipefail
mkdir -p .bin
cd .bin
if [ ! -x solc ]; then
  curl -sSL -o solc \
    https://binaries.soliditylang.org/linux-amd64/solc-linux-amd64-v0.8.20+commit.a1b79de6
  chmod +x solc
fi
ln -sf solc ssolc
./solc --version
echo "solc ready at .bin/solc (symlinked as .bin/ssolc)"
echo "Add .bin to PATH when running sforge, e.g.:"
echo "  export PATH=\"\$PWD/.bin:\$PATH\""
