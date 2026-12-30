# Optical descriptor provenance

E. Alpaydin and C. Kaynak (1998), [Optical Recognition of Handwritten Digits](https://doi.org/10.24432/C50P49), UCI Machine Learning Repository. [Source information](https://archive.ics.uci.edu/dataset/80/optical+recognition+of+handwritten+digits) and [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The data derivatives retain that attribution and license. No collection endorsement is implied.

The 64 sensor features are counts of active pixels in 4 by 4 blocks of a normalized handwritten symbol. The source separates training and test writers. We rescale by 16, select measured query descriptors from the test partition and prototype descriptors from the training partition, model independent uniform channel uncertainty and evaluate an anisotropic Gaussian similarity. Public records contain the resulting observations and expectations. They do not contain raw scans. The mathematical target is a constructed expectation and is not an observed class label or a calibrated model of a particular scanner.

Raw files from the repository's optdigits archive were downloaded on 2026-12-30. SHA-256 digests follow.

- optdigits.tra `e1b683cc211604fe8fd8c4417e6a69f31380e0c61d4af22e93cc21e9257ffedd`
- optdigits.tes `6ebb3d2fee246a4e99363262ddf8a00a3c41bee6014c373ed9d9216ba7f651b8`

Original code distribution terms remain open for discussion with maintainers.
