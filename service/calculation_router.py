"""
Calculation router: dispatches to the correct core-specific service (step 1)
then to the correct shared electrical service (step 2) based on phase and core.

Usage:
    from service.calculation_router import run_full_calculation

    results_dict = run_full_calculation(
        phase,                  # "1_phase_inductor" | "3_phase_inductor"
        core,                   # "Amorphous_core"   | "Crog_core" | "Kool_core"
        electrical_inputs,
        variable_inputs,
        insulation_coordination,
    )
"""

from service.amporphous_core_variable_calculations.amorphous_1ph_calc_service import amporphous_1ph_variable_calculations
from service.crgo_core_variable_calculations.crgo_1ph_calc_service import crgo_1ph_variable_calculations
from service.kool_mu_core_variable_calculations.kool_mu_1ph_calc_service import kool_mu_1ph_variable_calculations

from service.amporphous_core_variable_calculations.amorphous_3ph_calc_service import amporphous_3ph_variable_calculations
from service.crgo_core_variable_calculations.crgo_3ph_calc_service import crgo_3ph_variable_calculations
from service.kool_mu_core_variable_calculations.kool_mu_3ph_cal_service import kool_mu_3ph_variable_calculations

from service.electrical_design_calculations_service_1ph import electrical_design_calculations_service as electrical_1ph_service
from service.electrical_design_calculations_service_3ph import electrical_design_calculations_service as electrical_3ph_service


CORE_SERVICE_MAP = {
    ("1_phase_inductor", "Amorphous_core"): amporphous_1ph_variable_calculations,
    ("1_phase_inductor", "Crog_core"):      crgo_1ph_variable_calculations,
    ("1_phase_inductor", "Kool_core"):      kool_mu_1ph_variable_calculations,
    ("3_phase_inductor", "Amorphous_core"): amporphous_3ph_variable_calculations,
    ("3_phase_inductor", "Crog_core"):      crgo_3ph_variable_calculations,
    ("3_phase_inductor", "Kool_core"):      kool_mu_3ph_variable_calculations,
}

PHASE_SERVICE_MAP = {
    "1_phase_inductor": electrical_1ph_service,
    "3_phase_inductor": electrical_3ph_service,
}


def _normalize_key(phase, core):
    """Normalize user-facing selection strings to the canonical map keys."""
    phase = (phase or "").strip()
    core = (core or "").strip()
    return phase, core


def run_full_calculation(phase, core, electrical_inputs, variable_inputs, insulation_coordination):
    """Two-step calculation pipeline:

    Step 1 — core-specific variable calculations (unique per phase+core combo).
    Step 2 — shared electrical design calculations (unique per phase only),
             fed with the output of step 1.

    Returns the shared-service instance so callers can read any attribute.
    """
    phase, core = _normalize_key(phase, core)

    # Step 1: core-specific calculation
    core_svc_cls = CORE_SERVICE_MAP.get((phase, core))
    if core_svc_cls is None:
        raise ValueError(
            f"No core-specific service for phase={phase!r}, core={core!r}. "
            f"Valid combos: {list(CORE_SERVICE_MAP.keys())}"
        )

    core_svc = core_svc_cls()
    core_svc.design_calculations(electrical_inputs, variable_inputs, insulation_coordination)
    core_results = core_svc.__dict__.copy()
    core_results.pop("db", None)

    # Step 2: shared electrical calculation
    phase_svc_cls = PHASE_SERVICE_MAP.get(phase)
    if phase_svc_cls is None:
        raise ValueError(
            f"No electrical service for phase={phase!r}. "
            f"Valid phases: {list(PHASE_SERVICE_MAP.keys())}"
        )

    phase_svc = phase_svc_cls()
    phase_svc.design_calculations(
        electrical_inputs, variable_inputs, insulation_coordination, core_results
    )
    final_results = phase_svc.__dict__.copy()
    final_results.pop("db", None)

    return final_results
