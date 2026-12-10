"""Istar Neuron - research codebase for the open-weight model family.

The package is intentionally split in two halves:

* ``istar_neuron.core`` (pure standard library) - model configuration, analytic
  parameter counting, the resource estimator, data manifests and packing
  primitives.  These modules import nothing outside the standard library so
  they can be executed and unit-tested on a login node, in CI, or on a laptop.
* ``istar_neuron.torch_modules`` (optional) - the reference PyTorch model,
  trainer and evaluation harness.  ``torch`` is an optional dependency; the
  pure modules never import it.

Hardware note: the reference target is AMD Instinct MI210 (``gfx90a``, CDNA2),
which has no FP8 and no MXFP4 support and uses wave64.  Nothing in this
codebase assumes CUDA.
"""

__version__ = "0.1.0"

__all__ = ["__version__"]
