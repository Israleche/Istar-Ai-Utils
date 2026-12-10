"""Seeding utilities.

The goal is not bit-exact determinism across different GPU counts (which is
not achievable with data parallelism), but a *recorded and reproducible* random
stream: same seed on the same hardware and same world size must reproduce the
same run.
"""

from __future__ import annotations

import os
import random


def seed_everything(seed: int, *, deterministic: bool = False) -> int:
    """Seed Python, NumPy and (if present) PyTorch.

    Parameters
    ----------
    seed:
        Master seed.  Non-negative integer.
    deterministic:
        When true, ask PyTorch for deterministic kernels and disable cuDNN
        autotuning.  This is slower but reproducible; it is opt-in because on
        ``gfx90a`` some deterministic kernels do not exist.

    Returns
    -------
    The seed, for convenience.
    """
    if seed < 0:
        raise ValueError(f"seed must be non-negative, got {seed}")

    os.environ["PYTHONHASHSEED"] = str(seed)
    random.seed(seed)

    try:  # NumPy is optional for the pure-python modules.
        import numpy as np
    except ImportError:  # pragma: no cover - depends on the environment
        pass
    else:
        np.random.seed(seed % (2**32))

    try:  # PyTorch is optional too.
        import torch
    except ImportError:  # pragma: no cover - depends on the environment
        return seed

    torch.manual_seed(seed)
    if torch.cuda.is_available():  # pragma: no cover - no CUDA in CI
        torch.cuda.manual_seed_all(seed)

    if deterministic:
        torch.use_deterministic_algorithms(True, warn_only=True)
        if hasattr(torch.backends, "cudnn"):
            torch.backends.cudnn.benchmark = False
        if hasattr(torch.backends, "cudnn"):
            torch.backends.cudnn.deterministic = True
    return seed
