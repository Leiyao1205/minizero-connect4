import numpy as np
import torch


def test_environment_setup():
    board = np.zeros((6, 7), dtype=np.int8)
    assert board.shape == (6, 7)
    x = torch.zeros((1, 2, 6, 7), dtype=torch.float32)
    assert x.shape == (1, 2, 6, 7)
