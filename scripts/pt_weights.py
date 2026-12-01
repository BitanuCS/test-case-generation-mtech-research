"""Read the weights out of a pickled PyTorch MODEL object (torch.save(model)) without the library
that defined the model's classes. Non-torch classes (e.g. an old transformers T5 model, its
config, its GenerationConfig) are replaced by plain stand-ins that just keep their attributes;
then the module tree is walked and every parameter/buffer is collected under its usual name
("encoder.block.0.layer.0.SelfAttention.q.weight", ...).

Used for AsserT5's checkpoint (model-best.pt), so the weights load in any transformers version.
"""
import pickle
import types

import torch

KEEP = ("torch", "collections", "builtins", "copyreg", "_codecs", "numpy")


class _Stub:
    def __new__(cls, *a, **k):
        return object.__new__(cls)

    def __init__(self, *a, **k):
        pass

    def __setstate__(self, state):
        if isinstance(state, tuple) and len(state) == 2 and isinstance(state[1], dict):
            state = {**(state[0] or {}), **state[1]}
        if isinstance(state, dict):
            self.__dict__.update(state)

    def __call__(self, *a, **k):          # stand-in used as a function / constructor
        return _Stub()


STUBBED = set()


def _stub_class(mod, name):
    STUBBED.add(f"{mod}.{name}")
    return type(name, (_Stub,), {"__module__": "stub." + mod})


class _Unpickler(pickle.Unpickler):
    def find_class(self, mod, name):
        if mod == "__builtin__":
            mod = "builtins"
        if mod.split(".")[0] in KEEP:
            return super().find_class(mod, name)
        return _stub_class(mod, name)


stub_pickle = types.ModuleType("stub_pickle")
stub_pickle.Unpickler = _Unpickler
stub_pickle.load = lambda f, **kw: _Unpickler(f, **kw).load()
stub_pickle.__name__ = "pickle"


def _walk(obj, prefix, out, seen):
    if id(obj) in seen:
        return
    seen.add(id(obj))
    d = getattr(obj, "__dict__", {})
    for kind in ("_parameters", "_buffers"):
        for k, v in (d.get(kind) or {}).items():
            if v is not None:
                out[prefix + k] = v.detach() if hasattr(v, "detach") else v
    for k, child in (d.get("_modules") or {}).items():
        if child is not None:
            _walk(child, f"{prefix}{k}.", out, seen)


def load_state_dict(path, key="model"):
    ck = torch.load(path, map_location="cpu", pickle_module=stub_pickle, weights_only=False, mmap=True)
    model = ck[key] if isinstance(ck, dict) and key in ck else ck
    out = {}
    _walk(model, "", out, set())
    return out
