# Common CPU environment

The Dockerfile pins the Python base by digest and installs only the locked NumPy wheel. The lock covers the CPython 3.12 Linux arm64 and x86-64 wheels. No station file, solver or evaluation material enters the image. The build requires registry and package access. Experiment containers have no network.

The measured platform was Linux arm64. The [record](identity.json) distinguishes the multi-platform base, final local Docker image ID, config digest and checksum of the original `docker image save` export. On a trusted host with the recorded image loaded, run `python3 replay.py all --require-recorded-image` from the chain root. A separately built image may have different timestamps, architecture or digests. The default command reports any change and checks numerical portability. Only a run against the recorded ID is an identity replay.

For a different Linux architecture, establish a new immutable image, rerun every reference and control, and freeze that identity before formal evaluation. The current measurements cover arm64 only.
