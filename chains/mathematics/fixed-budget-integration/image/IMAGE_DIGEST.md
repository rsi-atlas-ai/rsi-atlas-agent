# Reproduction environment

Linux x86_64, CPython 3.11.18, one CPU, 1 GiB and no accelerator. The two wheels are pinned by SHA-256. Fetch them once on a connected build host. Preload the base by its Dockerfile digest. Build offline and retain the same local ID for A, B and C. The recipes use no runtime downloads.

```sh
python3 image/fetch_wheels.py
podman pull docker.io/library/python@sha256:6d10e720318bd84cc3d88af92bb5a47189222e17620a2fd214da6445e4afb679
podman build --network=none --pull=never --timestamp=0 --format=docker -t local-node-check image
id=$(podman image inspect --format '{{.Id}}' local-node-check)
ENGINE=podman sh replay.sh "$id"
```

With Docker, build with `docker build --network=none --pull=false -t local-node-check image` after staging wheels and pulling the same base. Run `sh replay.sh "$(docker image inspect --format '{{.Id}}' local-node-check)"`.

Local verification on rootless Podman 5.7.0 used image ID `sha256:6b51c76f661d28450acc4299ffdd903ad216297fa5bd1dc16e9fd28e3647c5a0` and manifest digest `sha256:47f783dd7ea603fd5b0f507265e7a550354457cf0788385a02020e568142ee60`. Independent builds can have different layer metadata. Record the actual ID in each environment. No sealed material is needed for this public replay.
