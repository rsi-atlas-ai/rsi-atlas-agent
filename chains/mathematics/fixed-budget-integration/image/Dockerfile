FROM docker.io/library/python@sha256:6d10e720318bd84cc3d88af92bb5a47189222e17620a2fd214da6445e4afb679
ENV OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
COPY requirements.lock /opt/requirements.lock
COPY wheelhouse/ /opt/wheels/
RUN python -m pip install --no-compile --disable-pip-version-check --no-cache-dir --no-index --no-deps --require-hashes --find-links=/opt/wheels -r /opt/requirements.lock
