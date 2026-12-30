#!/bin/sh
set -eu
cd "$(dirname "$0")"
engine=${ENGINE:-docker}
image=${1:?Pass a locally built immutable image ID}
case "$image" in
    sha256:*) image=${image#sha256:};;
esac
test "${#image}" -eq 64
work=$(mktemp -d "${HOME}/.node-replay.XXXXXXXX")
trap 'rm -rf "$work"' EXIT
for node in a b c
do
    python3 -B bundle.py "$node" "$work/node_$node"
    printf 'Node %s\n' "$node"
    "$engine" run --rm --network none --read-only --cpus=1 --memory=1g \
        --security-opt no-new-privileges --cap-drop=ALL --tmpfs /tmp:rw,size=128m \
        -v "$work/node_$node:/public:ro" -v "$PWD/check.py:/check.py:ro" \
        "$image" python -B /check.py /public
done
