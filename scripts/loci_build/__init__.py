"""Helpers for building palace furniture and props from code.

A palace script typically resets a collection, then fills it with Batch
objects (many primitives merged into one mesh), imported models, foliage and
a few lights.
"""
from .batch import Batch
from .foliage import Foliage, Light, occluders, solids
from .materials import emissive, fabric, plain
from .models import place
from .pbr import decal, glass, pbr
from .scene import collider, point_light, reset_collection

__all__ = ["Batch", "Foliage", "Light", "collider", "decal", "emissive", "fabric", "glass", "occluders", "pbr", "place", "plain",
           "point_light", "reset_collection", "solids"]
