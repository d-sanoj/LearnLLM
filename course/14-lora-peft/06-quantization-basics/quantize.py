"""Absmax int8/int4 quantisation, blockwise scales and int4 packing in NumPy."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

F32 = NDArray[np.float32]


def quantize(w: F32, bits: int = 8, block: int | None = None) -> tuple[NDArray[np.int8], F32]:
    qmax = 2 ** (bits - 1) - 1
    flat = w.reshape(-1)
    size = block or flat.size
    pad = (-flat.size) % size
    blocks = np.pad(flat, (0, pad)).reshape(-1, size)
    scales = np.abs(blocks).max(axis=1, keepdims=True) / qmax
    scales[scales == 0] = 1.0
    q = np.clip(np.round(blocks / scales), -qmax, qmax).astype(np.int8)
    return q, scales.astype(np.float32)


def dequantize(q: NDArray[np.int8], scales: F32, shape: tuple[int, ...]) -> F32:
    flat = (q.astype(np.float32) * scales).reshape(-1)
    return flat[: int(np.prod(shape))].reshape(shape)


def error(w: F32, bits: int, block: int | None = None) -> float:
    q, s = quantize(w, bits, block)
    return float(np.abs(dequantize(q, s, w.shape) - w).mean())


def pack_int4(q: NDArray[np.int8]) -> NDArray[np.uint8]:
    u = (q.reshape(-1).astype(np.int16) & 0x0F).astype(np.uint8)
    if u.size % 2:
        u = np.append(u, np.uint8(0))
    return (u[0::2] | (u[1::2] << 4)).astype(np.uint8)
