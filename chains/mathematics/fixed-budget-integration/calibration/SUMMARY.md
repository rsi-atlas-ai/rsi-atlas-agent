# Public starter replay

Measured in Linux ARM64 containers with CPython 3.11.18, one CPU, 768 MiB, a read-only root filesystem and no network. The Dockerfile and runner pin the same base digest.

```
python@sha256:460ebf263e489b10d56154d7e3f4380623a3dbbb28c1c71d49a0a9766864801d
```

| Node | Public training RMSE | Public validation RMSE | Two prediction runs |
| --- | ---: | ---: | --- |
| [A](node_a.json) | 0.00818215 | 0.01195270 | Identical |
| [B](node_b.json) | 0.01566910 | 0.01234475 | Identical |
| [C](node_c.json) | 0.01137752 | 0.00691075 | Identical |

Each split contains six distinct examples. These values check the code path. Different nodes use different examples and starters, so their absolute errors cannot be read as a difficulty ranking. Validation labels are removed from the prediction input by the smoke test. These are public development checks.

The proposed per-node weights for starter gain, successor gain and process evidence are 35/35/30, 25/40/35 and 20/45/35. The generic agent CLI still computes its built-in 10/30/60 composite. A track reviewer would need to approve the proposed rubric before using it. No model calibration sessions have been run. No model difficulty or separation result is claimed.
