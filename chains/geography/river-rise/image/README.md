# Shared runtime

Build from the chain root on Linux x86-64. This recipe uses the Python base digest in Dockerfile and the wheel hash in requirements.lock. It was built twice without a layer cache using Podman 5.8.1. Both builds produced the same local image identifier and manifest digest. Different engines can serialize layers differently. Compare the actual identity with [identity.json](identity.json) before replay.

```bash
podman build --timestamp 1798588800 --layers=false --no-cache --arch amd64 -t localhost/river-rise-winter:r2 image
podman image inspect localhost/river-rise-winter:r2 --format '{{.Id}} {{.Digest}}'
```

The local image ID is `sha256:1a929144c5ff5109e64518063ac26839c89e77388f1bd09617bbe1ec9c7a1e4a`. Its OCI manifest digest is `sha256:82246c771ede0ebbf1687c6ca1c24f4973847e0ada3ae87c003ad1763ebac0d4`. These refer to different objects. The container contains the runtime only. Mount an individual task's permitted inputs and code read-only. No reference data, future workspaces or credentials belong in this image. During execution the network is disabled and each output directory starts empty. If your build identity differs, record the new identity and rerun the reference suite before making a release claim.
