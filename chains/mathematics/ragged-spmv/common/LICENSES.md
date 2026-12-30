# LPnetlib matrix attribution

Derived from the LPnetlib group in the [SuiteSparse Matrix Collection](https://sparse.tamu.edu/about) under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The derivatives retain these terms. The accompanying source_metadata.txt for each task preserves the header details, authors and links. See Davis and Hu (2011), [The University of Florida Sparse Matrix Collection](https://doi.org/10.1145/2049662.2049663), and Kolodziej et al. (2019), [The SuiteSparse Matrix Collection Website Interface](https://doi.org/10.21105/joss.01244).

The public inputs are renamed row windows extracted from a source matrix. We sum duplicate coordinates on conversion to CSR, drop explicit zeros, reorder rows and remove unused columns. Column labels are also permuted in the final node. No endorsement is implied. All benchmark code was written independently. Original code terms await agreement with maintainers.
