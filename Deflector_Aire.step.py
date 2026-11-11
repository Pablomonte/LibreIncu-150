"""Parametric STEP part for the folded aluminium air deflector."""

from libreincu_redesign import make_deflector

# Bump when the shared geometry helper changes and an explicit regeneration is
# required for cached CAD packages.
SOURCE_REVISION = 3


def gen_step():
    return make_deflector()


if __name__ == "__main__":
    gen_step()

