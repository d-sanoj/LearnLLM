import torch

from torch_basics import LinearRegression, derivative_of_cube, fit, make_data


def test_autograd_derivative():
    assert derivative_of_cube(2.0) == 12.0


def test_broadcasting_like_numpy():
    m = torch.ones(3, 2)
    v = torch.tensor([1.0, 2.0])
    assert (m + v).tolist() == [[2.0, 3.0]] * 3


def test_training_recovers_true_parameters():
    x, y, true_w = make_data()
    torch.manual_seed(0)
    model = LinearRegression(2)
    losses = fit(model, x, y, steps=300)
    assert losses[-1] < losses[0] / 100
    assert torch.allclose(model.linear.weight.data.T, true_w, atol=0.05)
    assert abs(model.linear.bias.item() - 0.5) < 0.05


def test_inference_without_gradients():
    model = LinearRegression(2).eval()
    with torch.no_grad():
        out = model(torch.zeros(4, 2))
    assert out.shape == (4, 1) and not out.requires_grad
