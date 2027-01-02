# Experiment Container Image Identity

- **Tag**: `solvation-delta:v1`
- **Image ID**: `sha256:7fc8e4ad7539c4f994c85cf907038dfe4033b78b7409491c375423fd8ab2180d`
- **Platform**: `linux/amd64` (CPU-only)
- **Image size**: `405.8 MiB` (`425490183` bytes)
- **Saved archive SHA-256**: `adcde72d7e1feff985b4874d3a8dd6197920e0fb170f79fc2eeef37ad4107acb`
- **Base image multi-arch manifest index**: `python:3.12-slim-bookworm@sha256:632b142d1919e68b62ff253ce73cec78dc0ea7ae7809f096f50e36311ac3d0b2`
- **Base image `linux/amd64` ID**: `sha256:979e616872f487315bfcbf0363702aec93e81d3caa74ffd134082fa0e0631c68`
- **Runtime**: `Docker Engine 28.1.1`
- **Core packages**: Python `3.12.16`, NumPy `2.6.0`, SciPy `1.18.1`, scikit-learn `1.9.1`, RDKit `2026.09.3` (all installed with `--only-binary=:all: --require-hashes --no-deps` from [requirements.lock](requirements.lock))

## Build & Isolated Execution

```sh
docker build -t solvation-delta:v1 image/
```

Every training, inference, and evaluation container runs strictly offline under read-only non-root isolation:

```sh
docker run --rm --network=none --read-only --cap-drop=ALL \
  --security-opt=no-new-privileges --user=65534:65534 \
  --cpus=1 --memory=768m --memory-swap=768m --pids-limit=128 \
  --tmpfs /tmp:rw,nosuid,size=256m --workdir=/out -e HOME=/tmp ...
```
