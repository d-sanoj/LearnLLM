import numpy as np

from mlp import MLP, X_XOR, Y_XOR


def test_learns_xor():
    net = MLP(seed=1)
    losses = net.train(X_XOR, Y_XOR, steps=3000)
    assert losses[-1] < 0.05 < losses[0]
    preds = (net.forward(X_XOR)[0] > 0.5).astype(int)
    assert (preds == Y_XOR).all()


def test_wider_hidden_layer_is_robust_to_initialisation():
    # With 4 hidden units seed 0 gets stuck in a poor local minimum; 8 units succeed for every seed tried.
    stuck = MLP(n_hidden=4, seed=0).train(X_XOR, Y_XOR)[-1]
    assert stuck > 0.2
    for seed in range(5):
        assert MLP(n_hidden=8, seed=seed).train(X_XOR, Y_XOR)[-1] < 0.05


def test_gradients_match_numerical_estimate():
    net = MLP(seed=1)
    _, cache = net.forward(X_XOR)
    analytic = net.backward(cache, Y_XOR)
    eps = 1e-6
    for name, param in net.params.items():
        numeric = np.zeros_like(param)
        for idx in np.ndindex(param.shape):
            original = param[idx]
            param[idx] = original + eps
            plus = net.loss(net.forward(X_XOR)[0], Y_XOR)
            param[idx] = original - eps
            minus = net.loss(net.forward(X_XOR)[0], Y_XOR)
            param[idx] = original
            numeric[idx] = (plus - minus) / (2 * eps)
        assert np.allclose(analytic[name], numeric, atol=1e-6), name


def test_forward_shapes():
    out, cache = MLP(n_hidden=8).forward(X_XOR)
    assert out.shape == (4, 1) and cache["h"].shape == (4, 8)
    assert ((out > 0) & (out < 1)).all()
