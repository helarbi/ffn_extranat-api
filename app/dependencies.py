# -*- coding: utf-8 -*-
"""FastAPI dependencies."""

from functools import lru_cache
from extranatapi.wrapper import Wrapper
from extranatapi.cotation import Cotation


@lru_cache()
def get_wrapper() -> Wrapper:
    """Get Wrapper instance (singleton)."""
    return Wrapper(showprogress=False)


@lru_cache()
def get_cotation() -> Cotation:
    """Get Cotation instance (singleton)."""
    return Cotation()
