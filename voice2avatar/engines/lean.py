"""Build a model straight in its final precision on its final device.

VoxCPM creates its networks in 32-bit on the CPU and halves them afterwards. That needs about 9 GB of RAM before
a single weight is read, more than WSL has on a 16 GB computer. Weight tensors come from `torch.empty`, so this
redirects only that call; tables such as the rotary embedding are still computed in full precision.
"""

from __future__ import annotations

import torch
from torch.overrides import TorchFunctionMode


class LeanWeights(TorchFunctionMode):
    def __init__(self, device: str, dtype: torch.dtype) -> None:
        super().__init__()
        self.device, self.dtype = device, dtype

    def __torch_function__(self, func, types, args=(), kwargs=None):
        kwargs = dict(kwargs or {})
        if func is torch.empty:
            if kwargs.get("device") is None:
                kwargs["device"] = self.device
            if kwargs.get("dtype") is None:
                kwargs["dtype"] = self.dtype
        return func(*args, **kwargs)
