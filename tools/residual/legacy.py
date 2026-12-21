import sys, json, torch, hashlib
from pathlib import Path
from sss_integration.ascii_school_cuda import (
    identity,
    make_opt,
    save_checkpoint,
    load_checkpoint,
)
from sss_integration.ascii_q4 import Q4

root = Path(sys.argv[1])
torch.set_num_threads(1)
torch.manual_seed(4201)
torch.use_deterministic_algorithms(True)
net = torch.nn.Linear(32, 8)
opt = make_opt(net, 0.0001375)
q = Q4(net, "q4-direct", 4201)
q.encode(True)
x = torch.randn(6, 32)
y = torch.arange(6)
out = []
for i in range(4):
    q.expand()
    opt.zero_grad(set_to_none=True)
    loss = torch.nn.functional.cross_entropy(net(x), y)
    loss.backward()
    torch.nn.utils.clip_grad_norm_(
        net.parameters(), 1.0, foreach=True, error_if_nonfinite=True
    )
    q.before_step()
    opt.step()
    q.encode()
    q.expand()
    if i == 1:
        save_checkpoint(
            root,
            "legacy",
            dict(q=q.save(), opt=opt.state_dict(), bias=net.bias.detach(), cursor=2),
            0,
        )
        s = load_checkpoint(root / "legacy.pt")
        q.restore(s["q"])
        opt.load_state_dict(s["opt"])
        net.bias.data.copy_(s["bias"])
    out.append(
        dict(
            step=i + 1,
            pred=net(x).argmax(1).tolist(),
            loss=loss.item(),
            weights=identity(net),
            rng=hashlib.sha256(q.gen.get_state().numpy()).hexdigest(),
            m=hashlib.sha256(opt.state[net.weight]["exp_avg"].numpy()).hexdigest(),
            v=hashlib.sha256(opt.state[net.weight]["exp_avg_sq"].numpy()).hexdigest(),
        )
    )
(root / "baseline.json").write_text(json.dumps(out, sort_keys=True))
print(out[-1])
