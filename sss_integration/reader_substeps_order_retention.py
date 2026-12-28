"""Continue each existing rotation for two registered blocks without changing the old CLI."""

from sss.suites.ascii_school.reader_substeps_extension import continued
from sss.suites.ascii_school.reader_substeps_order_retention import BASE, STEP, SWITCH, parent, plan
from .reader_ba_long import require
from .reader_substeps_order_train import _main, _run
from .structured_smoke import clock


def layout(block, mini):
    parent(*block)
    init, stream, phase, end = block
    if mini:
        base = continued(stream, end)
        order = base[:2]+base[12288:12290]
        for index in range(SWITCH, end, STEP):
            chunk = base[index:index+6]
            order.extend(chunk[phase*2:]+chunk[:phase*2])
        return order, len(order)-6, [len(order)]
    return plan(*block), end-STEP, list(range(end-STEP+3072, end+1, 3072))


def run(folder, block, sink, device, *, incoming, mini=False):
    begin = clock(device)
    prev = parent(*block)
    require(incoming is not None and (not mini or device == "cpu"), "Need same-phase parent")
    earlier, pin, _, _ = incoming
    if not mini:
        from sss.suites.ascii_school.reader_substeps_order_pins import CHECKPOINTS
        base = pin if prev[-1] == BASE else earlier["design"]["parent"]
        require(base == CHECKPOINTS[prev[:3]], "Unregistered 49,152 ancestor")
    return _run(folder, block, sink, device, incoming, mini, begin, layout(block, mini), prev)


if __name__ == "__main__":
    _main(parent, run)
