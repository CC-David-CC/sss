"""Exact credit at a packet boundary shared by downstream consumers."""

from dataclasses import dataclass

import torch


@dataclass(frozen=True)
class DependencyManifest:
    """The complete, ordered consumer identities for one packet boundary."""

    consumers: tuple[str, ...]

    def __post_init__(self):
        if (type(self.consumers) is not tuple or not self.consumers
                or any(type(name) is not str or not name for name in self.consumers)
                or len(set(self.consumers)) != len(self.consumers)):
            raise ValueError("A frozen manifest requires unique consumer IDs")


def exact_credit(packet, manifest, named_losses):
    """Sum each scalar consumer's derivative with respect to `packet` once.

    The returned tensor is detached: using it as a vector-Jacobian product
    supplies first-order credit to the producer without replaying consumers.
    Every named consumer must participate. A missing gradient is an error.
    """
    if not isinstance(manifest, DependencyManifest):
        raise ValueError("A frozen dependency manifest is required")
    contributions = tuple(named_losses)
    if not isinstance(packet, torch.Tensor) or not packet.requires_grad or packet.numel() == 0:
        raise ValueError("Packet must require gradients")
    if any(type(item) is not tuple or len(item) != 2 or type(item[0]) is not str
           for item in contributions):
        raise ValueError("Each contribution needs a consumer ID and loss")
    names = [name for name, _ in contributions]
    if len(set(names)) != len(names):
        raise ValueError("Duplicate consumer ID")
    if set(names) != set(manifest.consumers):
        raise ValueError("Missing or unexpected consumer ID")
    losses = dict(contributions)
    if len({id(loss) for loss in losses.values()}) != len(losses):
        raise ValueError("Consumer losses must not alias")
    gradients = []
    for name in manifest.consumers:
        loss = losses[name]
        if not isinstance(loss, torch.Tensor) or loss.numel() != 1 or not loss.requires_grad:
            raise ValueError("Every consumer requires a differentiable scalar loss")
        gradient = torch.autograd.grad(loss, packet, retain_graph=True, allow_unused=True)[0]
        if gradient is None or gradient.shape != packet.shape or not torch.isfinite(gradient).all():
            raise ValueError("Missing or invalid consumer credit")
        gradients.append(gradient.detach())
    total = torch.stack(gradients).sum(dim=0)
    if not torch.isfinite(total).all():
        raise ValueError("Invalid total credit")
    return total


def shared_loss_credit(packet, manifest, named_consumers, loss):
    """Sum shared-loss derivatives for detached copies of one producer packet.

    Each consumer receives a distinct leaf copy with the same packet value.
    This prevents a shared autograd path from being counted twice. The result
    is the first-order credit to apply once to the original producer packet.
    """
    if not isinstance(manifest, DependencyManifest):
        raise ValueError("A frozen dependency manifest is required")
    entries = tuple(named_consumers)
    if any(type(item) is not tuple or len(item) != 2 or type(item[0]) is not str for item in entries):
        raise ValueError("Each consumer needs an ID and packet")
    names = [name for name, _ in entries]
    if len(set(names)) != len(names):
        raise ValueError("Duplicate consumer ID")
    if set(names) != set(manifest.consumers):
        raise ValueError("Missing or unexpected consumer ID")
    if not isinstance(packet, torch.Tensor) or not packet.requires_grad or packet.numel() == 0:
        raise ValueError("Packet must require gradients")
    by_name = dict(entries)
    copies = [by_name[name] for name in manifest.consumers]
    if len({id(value) for value in copies}) != len(copies):
        raise ValueError("Consumer packets must not alias")
    for value in copies:
        if (not isinstance(value, torch.Tensor) or not value.is_leaf or not value.requires_grad
                or value.shape != packet.shape or value.dtype != packet.dtype
                or value.device != packet.device or not torch.equal(value.detach(), packet.detach())):
            raise ValueError("Expected a detached copy of the packet")
    storage = [packet.untyped_storage().data_ptr(), *(value.untyped_storage().data_ptr() for value in copies)]
    if len(set(storage)) != len(storage):
        raise ValueError("Consumer packets must not share storage")
    if not isinstance(loss, torch.Tensor) or loss.numel() != 1 or not loss.requires_grad:
        raise ValueError("Expected a differentiable shared loss")
    gradients = torch.autograd.grad(loss, copies, retain_graph=True, allow_unused=True)
    if any(g is None or g.shape != packet.shape or not torch.isfinite(g).all() for g in gradients):
        raise ValueError("Missing or invalid consumer credit")
    total = torch.stack([g.detach() for g in gradients]).sum(dim=0)
    if not torch.isfinite(total).all():
        raise ValueError("Invalid total credit")
    return total
