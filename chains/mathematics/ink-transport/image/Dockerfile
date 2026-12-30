FROM python:3.12.12-slim-bookworm@sha256:593bd06efe90efa80dc4eee3948be7c0fde4134606dd40d8dd8dbcade98e669c
ENV OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
COPY requirements.txt /opt/requirements.txt
COPY wheels/ /opt/wheels/
RUN pip install --disable-pip-version-check --no-cache-dir --no-index --require-hashes --find-links=/opt/wheels -r /opt/requirements.txt
WORKDIR /tmp
USER 65534:65534
