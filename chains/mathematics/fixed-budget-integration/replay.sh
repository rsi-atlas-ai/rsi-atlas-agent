#!/bin/sh
# Use a fresh staging directory outside the checkout.
set -eu
cd "$(dirname "$0")"
work=$(mktemp -d "${HOME}/.rsi-integration.XXXXXXXX")
trap 'rm -rf "$work"' EXIT
img=python@sha256:460ebf263e489b10d56154d7e3f4380623a3dbbb28c1c71d49a0a9766864801d
for node in a b c
do
    python3 -B assemble.py "$node" "$work/node_$node"
    docker run --rm --network none --read-only --cpus=1 --memory=768m \
      --security-opt no-new-privileges --cap-drop=ALL --tmpfs /tmp:rw,size=32m \
      -v "$work/node_$node:/public:ro" -v "$PWD/smoke.py:/smoke.py:ro" \
      "$img" python -B /smoke.py /public > "$work/result-$node.json"
    printf 'Node %s\n' "$node"
    cat "$work/result-$node.json"
done
