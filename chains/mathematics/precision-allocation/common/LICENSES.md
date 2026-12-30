# Material records

Kam Hamidieh (2018), [Superconductivty Data](https://doi.org/10.24432/C53P47), UCI Machine Learning Repository, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The derivatives retain these terms. The original source reports critical temperature in kelvin and 81 numeric features. See [Hamidieh (2018)](https://arxiv.org/abs/1803.10260).

We retained the first record per exact feature vector, shuffled descriptors into disjoint pools, standardized the features within each pool and computed negative squared distances. Each row samples candidate supports without replacement. Scores are divided by a positive scale based on the median distance, shifted by their maximum, and represented in binary32. Measurements are used as the values being averaged. No original author endorsement is implied. Terms for the independently written code remain open.
