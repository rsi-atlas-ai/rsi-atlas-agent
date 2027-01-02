# Container Image Identity (`protein-bfactor:v1`)

This chain uses one shared, lightweight, CPU-only `linux/amd64` Docker image across all three nodes (`node_a`, `node_b`, `node_c`).

## Pinned Specification

- **Base image digest**: `python:3.12-slim-bookworm@sha256:632b142d1919e68b62ff253ce73cec78dc0ea7ae7809f096f50e36311ac3d0b2`
- **Base layer ID (`linux/amd64`)**: `sha256:979e616872f487315bfcbf0363702aec93e81d3caa74ffd134082fa0e0631c68`
- **Built image tag**: `protein-bfactor:v1`
- **Built image ID**: `sha256:2ac2ea36ac5060bbb0efc769f82e9c3f1e26da1864d67991d1b9551a1a4c39cc`
- **Platform**: `linux/amd64`
- **Python**: `3.12.16`
- **Pinned wheels** (cryptographically verified with `pip install --only-binary=:all: --require-hashes --no-deps`):
  - `numpy==2.3.5`
  - `scipy==1.16.3`
- **Determinism env**: `PYTHONDONTWRITEBYTECODE=1`, `PYTHONHASHSEED=0`, `OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1`
- **Uncompressed image size**: `277,184,020` bytes (~264 MiB; ~105 MiB compressed)

## Build & Hardened Runtime Check

```sh
docker build -t protein-bfactor:v1 image/
docker image inspect protein-bfactor:v1 --format '{{.Id}}'
docker run --rm --network=none --read-only --cap-drop=ALL \
  --security-opt=no-new-privileges --user=65534:65534 \
  --cpus=1 --memory=768m --memory-swap=768m --pids-limit=128 \
  --tmpfs /tmp:rw,nosuid,size=64m --env HOME=/tmp \
  --entrypoint python protein-bfactor:v1 \
  -c "import numpy, scipy; print(numpy.__version__, scipy.__version__)"
```

All training, prediction, and evaluation runs execute offline (`--network=none`) as UID/GID `65534:65534` on a read-only root filesystem.
