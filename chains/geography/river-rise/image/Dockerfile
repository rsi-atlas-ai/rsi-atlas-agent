FROM docker.io/library/python@sha256:139b4d7d7a59d354cc889099e972f4b3e1652b71ee03209024e74c76660d8ac7
COPY requirements.lock /opt/requirements.lock
RUN python -m pip install --no-cache-dir --no-compile --disable-pip-version-check --only-binary=:all: --no-deps --require-hashes -r /opt/requirements.lock
ENV OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /task
