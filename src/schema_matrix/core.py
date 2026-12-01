"""Compatibility checks for a deliberately small JSON-record schema model."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Field:
    type: str
    required: bool = False
    nullable: bool = False
    enum: frozenset[str] | None = None

@dataclass(frozen=True)
class Schema:
    fields: dict[str, Field]

@dataclass(frozen=True)
class Compatibility:
    backward: bool  # new consumer can read records written with old schema
    forward: bool   # old consumer can read records written with new schema
    backward_reasons: tuple[str, ...]
    forward_reasons: tuple[str, ...]


def compare(old: Schema, new: Schema) -> Compatibility:
    """Check structural compatibility for flat JSON objects, not a full schema spec."""
    back, forward = [], []
    for name, nf in new.fields.items():
        of = old.fields.get(name)
        if of is None:
            if nf.required:
                back.append(f"new required field {name!r} is absent from old records")
            continue
        if of.type != nf.type:
            back.append(f"field {name!r} changes type {of.type!r} -> {nf.type!r}")
            forward.append(f"field {name!r} changes type {of.type!r} -> {nf.type!r}")
        if of.nullable and not nf.nullable:
            back.append(f"field {name!r} no longer accepts null from old records")
        if not of.nullable and nf.nullable:
            forward.append(f"field {name!r} may now be null for old consumers")
        if of.enum is not None and nf.enum is not None:
            if not of.enum <= nf.enum:
                back.append(f"field {name!r} narrows values accepted from old records")
            if not nf.enum <= of.enum:
                forward.append(f"field {name!r} adds values unknown to old consumers")
        if not of.required and nf.required:
            back.append(f"field {name!r} becomes required but may be missing in old records")
    for name, of in old.fields.items():
        if name not in new.fields and of.required:
            forward.append(f"required field {name!r} was removed from new records")
    return Compatibility(not back, not forward, tuple(back), tuple(forward))
