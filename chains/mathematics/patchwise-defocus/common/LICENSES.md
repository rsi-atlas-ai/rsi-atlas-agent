# Image provenance

The public train and validation files contain disjoint crops of four sample images from [scikit-image 0.24.0](https://pypi.org/project/scikit-image/0.24.0/). [The image-specific notes](https://scikit-image.org/docs/stable/api/skimage.data.html) document their individual rights.

| Image | Attribution | Terms |
| --- | --- | --- |
| camera.png | Lav Varshney | CC0, replacement from version 0.18 onward |
| coffee.png | Rachel Michetti | CC0 |
| chelsea.png | Stefan van der Walt | CC0 |
| text.png | Corner.png, Wikimedia Commons, as documented by scikit-image | Released to the public domain |

[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The files were read from the PyPI CPython 3.11 manylinux x86_64 wheel (SHA-256 fa27b3a0dbad807b966b8db2d78da734cb812ca4787f7fbb143764800ce2fa9c). No scikit-image code is included. Transformations include conversion to 8-bit luminance, division by 255, nonoverlapping cropping and controlled optical degradations. The numeric labels are clean crops under this convention. The draft specifies no additional terms for original code pending project review.
