"""Display ECM conductance without changing stored current measurements.

AC assumes zero phase difference and matching current/voltage amplitude
conventions. These are electrode conductances, not bulk conductivities.
"""

APPLIED_VOLTAGE = {"AC": 2.0, "DC": 1000.0}


def conductance_ns(current_a, mode="AC"):
    """Convert current in A to conductance in nS using G = I / V."""
    return current_a * (1e9 / APPLIED_VOLTAGE[mode])
