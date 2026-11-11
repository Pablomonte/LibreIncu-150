"""STEP-first parametric assembly for the current LibreIncu redesign."""

from libreincu_redesign import make_assembly

# Bump when the shared geometry helper changes and an explicit regeneration is
# required for cached CAD packages.
SOURCE_REVISION = 7


def gen_step():
    return make_assembly()


if __name__ == "__main__":
    gen_step()

