# Runtime Container Image Digest

This chain uses one shared, CPU-only `linux/amd64` Docker image across all three nodes (`node_a`, `node_b`, `node_c`).

- **Tag**: `ecg-precordial:v1`
- **Image ID**: `sha256:0f8dd9e84dbbeb713cff232cc3fa36c1cab47a95b43b393dbcd14092d88e14a0`
- **Platform**: `linux/amd64`
- **Base image digest**: `python:3.12-slim-bookworm@sha256:632b142d1919e68b62ff253ce73cec78dc0ea7ae7809f096f50e36311ac3d0b2`
- **Runtime**: `Docker Engine 28.1.1`
- **Python**: `3.12.16`
- **Pinned scientific packages**: `numpy==2.2.6`, `scipy==1.15.3` (hash-verified wheels in `requirements.lock`)
- **Uncompressed image size**: `287.4 MiB`

## Build and Verify

```bash
docker build --platform linux/amd64 -t ecg-precordial:v1 image/
docker image inspect ecg-precordial:v1 --format '{{.Id}}'
docker run --rm --network=none --read-only --cap-drop=ALL \
  --security-opt=no-new-privileges --user=65534:65534 --cpus=1 \
  --memory=768m --memory-swap=768m --pids-limit=128 \
  --tmpfs /tmp:rw,nosuid,size=256m -e HOME=/tmp \
  --entrypoint python ecg-precordial:v1 -c "import numpy, scipy; print(numpy.__version__, scipy.__version__)"
```

All container runs execute offline (`--network=none`) as UID/GID `65534:65534` with a read-only root filesystem and deterministic single-threaded BLAS (`OPENBLAS_NUM_THREADS=1`, `OMP_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `PYTHONHASHSEED=0`).
