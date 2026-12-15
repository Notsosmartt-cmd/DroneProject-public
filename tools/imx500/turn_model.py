"""Turn a YOLO11 detector so that it sees pictures rotated 90 degrees clockwise as it saw upright ones. No training.

    python tools/imx500/turn_model.py IN.pt OUT.pt [--plain-pad]       then score or export OUT.pt as any other model

The camera's chip runs its detector on the sensor's picture, and the sensor is mounted on its side (the world's up is at
the picture's right edge: the upright picture turned clockwise). The chip cannot be given a turned picture. But a
convolution of a turned picture with a turned filter is the turned result of the upright one, so turning every filter
turns the whole network. Three things need care:
  - filters that step by 2 start at the first pixel; seen from the other end they start at the second, so their padding
    goes to the right side only (--plain-pad leaves it, a shift of one pixel at each such layer);
  - the box outputs are distances to the left, top, right and bottom edge: turned clockwise, they change places;
  - the attention block treats all places alike, and pooling and upsampling are the same from every side.
"""
import argparse

import torch
import torch.nn as nn
from ultralytics import YOLO


def turn(model, plain_pad=False):
    model.fuse()                        # batch norms into their convolutions, as every export does anyway
    with torch.no_grad():
        for m in list(model.modules()):
            if isinstance(m, nn.Conv2d):
                assert m.kernel_size[0] == m.kernel_size[1], m
                m.weight.data = torch.rot90(m.weight.data, -1, [2, 3]).contiguous()
        if not plain_pad:
            for m in model.modules():
                c = getattr(m, "conv", None)
                if isinstance(c, nn.Conv2d) and c.stride == (2, 2) and c.kernel_size == (3, 3):
                    assert c.padding == (1, 1), c
                    c.padding = (0, 0)
                    m.conv = nn.Sequential(nn.ZeroPad2d((0, 1, 1, 1)), c)   # left, right, top, bottom
        head = model.model[-1]
        r = head.reg_max
        order = torch.cat([torch.arange(k * r, (k + 1) * r) for k in (3, 0, 1, 2)])   # new l, t, r, b = old b, l, t, r
        for seq in head.cv2:
            last = seq[-1]
            last.weight.data = last.weight.data[order].clone()
            last.bias.data = last.bias.data[order].clone()
    return model


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--plain-pad", action="store_true")
    a = ap.parse_args()
    y = YOLO(a.src)
    turn(y.model, a.plain_pad)
    y.save(a.dst)
    print("saved", a.dst)
