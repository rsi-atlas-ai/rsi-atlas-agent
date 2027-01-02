ARG BASE_IMAGE=python:3.12-slim-bookworm@sha256:632b142d1919e68b62ff253ce73cec78dc0ea7ae7809f096f50e36311ac3d0b2
FROM ${BASE_IMAGE}
ARG PIP_INDEX_URL=https://pypi.org/simple
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
COPY requirements.lock /opt/ecg/requirements.lock
RUN python -m pip install --index-url "${PIP_INDEX_URL}" --no-cache-dir --no-compile --only-binary=:all: --require-hashes --no-deps --disable-pip-version-check -r /opt/ecg/requirements.lock
