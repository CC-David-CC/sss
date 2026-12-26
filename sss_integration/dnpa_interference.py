"""Compare flat, masked and practice-permuted views at equal dense shape."""

import torch

from sss.suites.ascii_school.dnpa_interference import ARMS, generate, select
from .dnpa_compose import Run
from .dnpa_compose_train import main


class Views(Run):
    def __init__(self, net, seed, arm, device):
        if arm not in ARMS:
            raise ValueError("Unknown interference arm")
        self.mode, _, update = arm.rpartition("_")
        super().__init__(net, seed, update, device)

    def predict(self, inputs, *, practice):
        first, second, tag = inputs.split((3, 3, 1), -1)

        def sibling(x):
            if self.mode == "masked":
                return torch.zeros_like(x)
            if self.mode == "shift" and practice:
                return x.roll(13, 0)
            return x

        views = torch.stack((torch.cat((first, sibling(second), tag), 1),
                             torch.cat((sibling(first), second, tag), 1)), 1)
        output = self.policy(views)
        return torch.stack((output[:, 0, :3], output[:, 1, 3:]), 1)


if __name__ == "__main__":
    main(factory=Views, generate_panels=generate, choose=select, arms=ARMS, benchmark="soft")
