import numpy as np

from quantize import dequantize, error, pack_int4, quantize, size_bytes, unpack_int4

RNG = np.random.default_rng(0)


def test_int8_round_trip_is_close() -> None:
    w = RNG.normal(size=(64, 64)).astype(np.float32)
    q, s = quantize(w, 8)
    assert q.dtype == np.int8 and np.abs(q).max() == 127
    assert np.abs(dequantize(q, s, w.shape) - w).max() <= s.max() / 2 + 1e-6


def test_fewer_bits_more_error() -> None:
    w = RNG.normal(size=4096).astype(np.float32)
    assert error(w, 4, block=64) > error(w, 8, block=64)


def test_blockwise_helps_with_outliers() -> None:
    w = RNG.normal(size=4096).astype(np.float32)
    w[7] = 80.0
    assert error(w, 8, block=64) < error(w, 8) / 5


def test_int4_packing() -> None:
    q, _ = quantize(RNG.normal(size=33).astype(np.float32), bits=4)
    flat = q.reshape(-1)[:33]
    packed = pack_int4(flat)
    assert packed.size == 17
    np.testing.assert_array_equal(unpack_int4(packed, 33), flat)


def test_size() -> None:
    assert size_bytes(1_000_000 * 64, bits=4, block=64) == 32_000_000 + 2_000_000
