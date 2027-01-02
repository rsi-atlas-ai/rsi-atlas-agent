# Contribution Record

Proposing contributor — Junhao Chen, Tsinghua University (GitHub `@yisuanwang`).

## Scope & AI-Assistance Disclosure
The proposing contributor defined the scientific progression, non-redundancy and anti-leakage controls, mechanism-ablation design, container pinning requirements, and verification gates. An LLM coding assistant assisted extensively with RCSB PDB curation scripts, structural biology feature baselines, container packaging, automated unit/negative-case testing, and documentation drafting. Human technical review, CRediT roles, and manuscript approval remain to be confirmed. This record makes no authorship claim.

## Experimental Data Attribution
All protein 3D coordinates, amino acid sequences, diffraction resolutions, and experimental crystallographic C-alpha B-factors are derived from open experimental X-ray structures deposited in the **RCSB Protein Data Bank (PDB)** under the **CC0 1.0 Universal Public Domain Dedication**:
- Berman, H. M., Westbrook, J., Feng, Z., Gilliland, G., Bhat, T. N., Weissig, H., Shindyalov, I. N., & Bourne, P. E. (2000). The Protein Data Bank. *Nucleic Acids Research*, 28(1), 235–242. DOI: `10.1093/nar/28.1.235`. Accessed 2027-01-02 via `https://search.rcsb.org/rcsbsearch/v2/query`, `https://data.rcsb.org/graphql`, and `https://files.rcsb.org/download/<PDBID>.pdb`.

No ownership of the experimental measurements or endorsement by RCSB PDB or depositing crystallographers is claimed.

## Mathematical & Biophysical Method Sources
All starter, diagnostic, and sealed-reference implementations were written from scratch for this benchmark based on the published mathematical formulations:
- Halle, B. (2002). Flexibility and packing in proteins. *Proceedings of the National Academy of Sciences*, 99(3), 1274–1279. DOI: `10.1073/pnas.032522499`.
- Bahar, I., Atilgan, A. R., & Erman, B. (1997). Direct evaluation of thermal fluctuations in proteins using a single-parameter harmonic potential. *Folding and Design*, 2(3), 173–181. DOI: `10.1016/S1359-0278(97)00024-2`.
- Yang, L., Song, G., & Jernigan, R. L. (2009). Protein elastic network models and the ranges of cooperativity. *Proceedings of the National Academy of Sciences*, 106(30), 12347–12352. DOI: `10.1073/pnas.0902159106`.

No third-party paper text, figures, external codebases, pretrained model weights, API keys, or personal records are included. All private evaluation targets, hidden test inputs, private evaluator code, and sealed reference implementations are isolated strictly outside this public repository for separate reviewer handoff.
