"""Controller-only saves. A child cannot change its parent or silently reset its optimizer."""

from io import BytesIO

import torch

from sss.records import digest
from sss.suites.ascii_school.learned.diagnose import need
from sss.suites.ascii_school.learned.ledger import publish, stable
from ..dnpa_probe import identity
from ..dnpa_regularization import full_match
from .controller import SETTINGS, fresh_policy


def snapshot(policy, opt, identity_record, step, evaluation):
    need(not policy.training and all(p.grad is None for p in policy.parameters()), "Uncommitted gradients")
    slots = list(opt.state.values())
    need((not step and not slots) or (len(slots) == len(list(policy.parameters())) and all(
        int(s["step"]) == step for s in slots)), "Controller optimizer clock")
    return dict(version=1, settings=SETTINGS, policy=policy.state_dict(), optimizer=opt.state_dict(),
                identity=identity_record, step=step, cursor=step*8, rng=torch.get_rng_state(),
                model=identity(policy), evaluation=digest(evaluation))


def save(path, policy, opt, identity_record, step, evaluation):
    obj = snapshot(policy, opt, identity_record, step, evaluation)
    buf = BytesIO()
    torch.save(obj, buf)
    buf.seek(0)
    need(full_match(obj, torch.load(buf, map_location="cpu", weights_only=True)), "Snapshot corruption")
    return publish(path, buf.getvalue())


def restore(path, pin, record, step):
    raw = stable(path, pin)
    obj = torch.load(BytesIO(raw), map_location="cpu", weights_only=True)
    need(obj["settings"] == SETTINGS and obj["identity"] == record and obj["version"] == 1
         and obj["step"] == step and obj["cursor"] == step*8, "Incompatible controller state")
    policy, opt = fresh_policy(record["seed"])
    policy.load_state_dict(obj["policy"], strict=True)
    policy.eval()
    opt.load_state_dict(obj["optimizer"])
    torch.set_rng_state(obj["rng"])
    need(identity(policy) == obj["model"] and full_match(opt.state_dict(), obj["optimizer"])
         and torch.equal(obj["rng"], torch.get_rng_state()), "Controller restore drift")
    return policy, opt, obj["evaluation"]
