"""Shared column type helpers for the models."""
import enum

from sqlalchemy import Enum


def enum_type(enum_class: type[enum.Enum], name: str) -> Enum:
    """PostgreSQL enum that stores the member *values* (e.g. 'confirmed'), not the names."""
    return Enum(enum_class, name=name, values_callable=lambda e: [m.value for m in e])
