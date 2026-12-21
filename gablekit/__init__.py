"""Reproducible, in-memory building sprites."""
from io import BytesIO
from .design import VERSION as __version__, plan, validate


def replay(design):
    """Return transparent PNG bytes from a JSON-native design."""
    validate(design)
    from .drawing import render
    image=render(design)
    stream=BytesIO()
    image.save(stream,format='PNG')
    return stream.getvalue()


def generate(use,seed,*,lot=(5,4),door=None,recipe=None,world='timber',covering=None,form=None):
    """Return (PNG bytes, JSON-compatible design), without touching the filesystem."""
    design=plan(use,seed,lot=lot,door=door,recipe=recipe,world=world,covering=covering,form=form)
    return replay(design),design
