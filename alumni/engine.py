import ctypes as c

import numpy as np

lib = c.CDLL("./plays.so")
lib.games.restype = None
lib.games.argtypes = [c.c_int, c.c_void_p, c.c_void_p, c.c_uint64]


def play(x, seed):
    if x.shape[-1] != 14:
        raise ValueError("Expected seven inputs per team")
    x = np.ascontiguousarray(x, dtype="d").reshape(-1, 14)
    y = np.empty((len(x), 5))
    lib.games(
        len(x), c.c_void_p(x.ctypes.data), c.c_void_p(y.ctypes.data), c.c_uint64(seed)
    )
    return y


def base(a, b):
    def side(x):
        return np.stack(
            [x, x, x * 0 + 0.55, x * 0 + 0.27, x * 0, x * 0, x * 0 + 1.5], -1
        )

    return np.concatenate([side(a), side(b)], -1)


if __name__ == "__main__":
    x = np.repeat(np.arange(-8, 9, 4), 10000)
    y = play(base(x, -x), 567)
    print(
        y.mean(0),
        np.std((y[:, 0] - y[:, 1])[x == 0]),
        y[:, 0].reshape(-1, 10000).mean(1),
    )
