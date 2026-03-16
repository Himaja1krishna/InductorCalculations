import sys
import os
import traceback
import asyncio
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, os.path.dirname(__file__))

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from inputs import Inputs
from service.insulation_coordination_service import insulation_coordination_service
from service.calculation_router import run_full_calculation
from service.femm_simulation_service import femm_simulation_service
from service.thermal_analysis_service import ThermalAnalysisService
from service.energy_values_service import energy_values_service
from service.test_condition_service import test_condition_service

from repository.insulation_coordination_repo import InsulationCoordinationRepository
from repository.electrical_design_calculations_repo import ElectricalDesignCalculationsRepo
from repository.femm_simulation_repo import FemmSimulationValuesRepo
from repository.thermal_analysis_repo_dc import WithoutAcThermalAnalysisRepo
from repository.energy_values_repo import EnergyValuesRepo
from repository.test_condition_repo import TestConditionRepo

app = FastAPI(title="Inductor Design Tool")
_pool = ThreadPoolExecutor(max_workers=4)

app.mount("/static", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "static")), name="static")
templates = Jinja2Templates(directory=os.path.join(os.path.dirname(__file__), "templates"))

defaults = Inputs()


@app.get("/", response_class=HTMLResponse)
async def selection(request: Request):
    """Landing selection: phase type and core type. Persisted in session then user goes to /inputs."""
    return templates.TemplateResponse("selection.html", {"request": request})


@app.get("/inputs", response_class=HTMLResponse)
async def index(request: Request):
    """Base Inputs page; expects selectedPhase and selectedCore from session (set on selection page)."""
    return templates.TemplateResponse("index.html", {
        "request": request,
        "electrical_defaults": defaults.electrical_inputs(),
        "thermal_defaults": defaults.thermal_inputs(),
    })


FIXED_ELECTRICAL_DEFAULTS = {
    "strand_to_strand_gap": 0.050,
    "turn_to_turn_gap": 0.050,
    "gap_bet_layer_to_layer": 0.127,
    "airgap_locations_limb": 1,
    "end_turn_insulation_thickness": 0.125,
    "Gap_Between_Bobbin_Core_width_Side": 1,
    "Gap_Between_Bobbin_Core_depth_Side": 1,
    "core_stack": 0,
    "femm_loss": 0,
    "femm_total_airgap_limb": 0,
}


@app.post("/api/submit-base-inputs")
async def submit_base_inputs(request: Request):
    body = await request.json()
    electrical_inputs = body.get("electrical_inputs")
    thermal_inputs = body.get("thermal_inputs")

    if not electrical_inputs:
        return JSONResponse({"error": "electrical_inputs are required"}, status_code=400)

    merged = {**FIXED_ELECTRICAL_DEFAULTS, **electrical_inputs}

    return JSONResponse({
        "status": "ok",
        "electrical_inputs": merged,
        "thermal_inputs": thermal_inputs,
    })


@app.get("/api/variable-defaults")
async def variable_defaults_api(phase: str = "", core: str = ""):
    """Return the variable-input field defaults for a given phase/core combo."""
    return JSONResponse(defaults.variable_inputs(phase or None, core or None))


@app.get("/design", response_class=HTMLResponse)
async def design_page(request: Request):
    return templates.TemplateResponse("design.html", {"request": request})


def _get_insulation_coords(electrical_inputs, user_id, project_name):
    """Compute insulation coordination and persist to repo."""
    ic_svc = insulation_coordination_service()
    ic_svc.insulation_coordination(electrical_inputs)
    insulation_coords = {
        "creepage": ic_svc.creepage,
        "clearance": ic_svc.clearance,
        "req_clearance_dist_op": ic_svc.req_clearance_dist_op,
        "req_clearance_dist_iso": ic_svc.req_clearance_dist_iso,
    }
    try:
        ic_repo = InsulationCoordinationRepository()
        ic_repo.insert_insulation_coordinations(user_id, project_name, insulation_coords)
    except Exception as e:
        print(f"Warning: could not save insulation coords to repo: {e}")
    return insulation_coords


def _run_pipeline(phase, core, electrical_inputs, variable_inputs, thermal_inputs):
    """Run the full calculation pipeline (everything except FEMM).

    Uses the calculation router to dispatch to the correct core-specific
    and phase-specific services based on the user's selection.

    Returns dict with design_calculations, thermal_analysis, energy_values,
    and test_conditions results.
    """
    user_id = electrical_inputs.get("user_id", 1)
    project_name = electrical_inputs.get("project_name", "project1")

    # 1. Insulation coordination
    insulation_coords = _get_insulation_coords(electrical_inputs, user_id, project_name)

    # 2. Design calculations via calculation router (core-specific → shared electrical)
    print("electrical inputs in pipeline", electrical_inputs)
    design_calcs_full = run_full_calculation(
        phase, core, electrical_inputs, variable_inputs, insulation_coords
    )
    
    try:
        dc_repo = ElectricalDesignCalculationsRepo()
        dc_repo.insert_design_calculation(project_name, design_calcs_full)
    except Exception as e:
        print(f"Warning: could not save design calcs to repo: {e}")

    # Return only the 15 design fields for the UI, in display order
    DESIGN_CALC_KEYS = [
        "total_cost", "total_height", "total_breadth", "total_length",
        "overall_typical_cond_area", "overall_conductor_thickness", "overall_conductor_width",
        "allowed_max_flux_density", "mass_without_clamps", "coil_height",
        "corner_dimension_per_side", "flat_depth_surface_per_side", "flat_width_surface_per_side",
        "length_coil_femm", "bobbin_plate_thickness",
    ]
    design_calcs = {k: design_calcs_full.get(k) for k in DESIGN_CALC_KEYS if k in design_calcs_full}

    # 3. Thermal analysis (DC mode = 1)
    thermal = thermal_inputs or defaults.thermal_inputs()
    ta_svc = ThermalAnalysisService()
    ta_svc.get_thermal_analysis_(1, design_calcs_full, electrical_inputs, thermal, variable_inputs)
    thermal_results = {
        "total_heat_transfer": ta_svc.total_heat_transfer_output,
        "airflow_required": ta_svc.airflow_required,
        "dissipation_utilization": ta_svc.dissipation_utilization_output,
    }

    try:
        ta_repo = WithoutAcThermalAnalysisRepo()
        ta_repo.insert_without_ac(user_id, project_name, {
            "total_heat_transfer_output": ta_svc.total_heat_transfer_output,
            "airflow_required": ta_svc.airflow_required,
            "dissipation_utilization_output": ta_svc.dissipation_utilization_output,
        })
    except Exception as e:
        print(f"Warning: could not save thermal analysis to repo: {e}")

    # 4. Energy values
    ev_svc = energy_values_service()
    ev_svc.get_energy_value(electrical_inputs, design_calcs_full)
    energy_results = {
        "energy": ev_svc.energy,
        "energy_per_volume": ev_svc.energy_per_volume,
        "energy_per_cost": ev_svc.energy_per_cost,
        "energy_per_mass": ev_svc.energy_per_mass,
        "target_value": ev_svc.target_value,
    }

    try:
        ev_repo = EnergyValuesRepo()
        ev_repo.insert_energy_values(user_id, project_name, {
            "energy": ev_svc.energy,
            "energy_per_volume": ev_svc.energy_per_volume,
            "energy_per_cost": ev_svc.energy_per_cost,
            "energy_per_mass": ev_svc.energy_per_mass,
            "target_cell": ev_svc.target_value,
        })
    except Exception as e:
        print(f"Warning: could not save energy values to repo: {e}")

    # 5. Test conditions
    tc_svc = test_condition_service()
    design_calcs_for_tc = dict(design_calcs_full)
    design_calcs_for_tc["allowed_flux_density"] = design_calcs.get("allowed_max_flux_density", 0)
    design_calcs_for_tc["overall_conductor_thinckness"] = design_calcs.get("overall_conductor_thickness", 0)
    design_calcs_for_tc["total_heat_transfer_C_and_R"] = ta_svc.total_heat_transfer_C_and_R

    tc_svc.get_test_condition(design_calcs_for_tc, thermal_results)
    test_results = {
        "max_flux_density": tc_svc.max_flux_density,
        "window_height": tc_svc.window_height,
        "window_width": tc_svc.window_width,
        "aspect_ratio": tc_svc.aspect_ratio,
        "thermal_design": tc_svc.thermal_design,
        "thermal_dissipation": tc_svc.thermal_dissipation,
        "final_condition": tc_svc.final_condition,
    }

    try:
        tc_repo = TestConditionRepo()
        tc_repo.insert_test_condition(user_id, project_name, test_results)
    except Exception as e:
        print(f"Warning: could not save test conditions to repo: {e}")

    return {
        "design_calculations": design_calcs,
        "thermal_analysis": thermal_results,
        "energy_values": energy_results,
        "test_conditions": test_results,
    }


@app.post("/api/dashboard")
async def dashboard(request: Request):
    body = await request.json()
    phase = body.get("selected_phase", "")
    core = body.get("selected_core", "")
    electrical_inputs = body.get("electrical_inputs")
    variable_inputs = body.get("variable_inputs")
    thermal_inputs = body.get("thermal_inputs")

    if not electrical_inputs or not variable_inputs:
        return JSONResponse({"error": "electrical_inputs and variable_inputs are required"}, status_code=400)
    if not phase or not core:
        return JSONResponse({"error": "selected_phase and selected_core are required"}, status_code=400)

    try:
        loop = asyncio.get_event_loop()
        results = await loop.run_in_executor(
            _pool, _run_pipeline, phase, core, electrical_inputs, variable_inputs, thermal_inputs
        )
        return JSONResponse(results)
    except Exception as e:
        traceback.print_exc()
        return JSONResponse({"error": str(e)}, status_code=500)


@app.post("/api/run-fem")
async def run_fem(request: Request):
    body = await request.json()
    phase = body.get("selected_phase", "")
    core = body.get("selected_core", "")
    electrical_inputs = body.get("electrical_inputs")
    variable_inputs = body.get("variable_inputs")

    if not electrical_inputs or not variable_inputs:
        return JSONResponse({"error": "electrical_inputs and variable_inputs are required"}, status_code=400)
    if not phase or not core:
        return JSONResponse({"error": "selected_phase and selected_core are required"}, status_code=400)

    try:
        loop = asyncio.get_event_loop()
        femm_results = await loop.run_in_executor(
            _pool, _run_fem_pipeline, phase, core, electrical_inputs, variable_inputs
        )
        return JSONResponse(femm_results)
    except Exception as e:
        traceback.print_exc()
        return JSONResponse({"error": str(e)}, status_code=500)


def _run_fem_pipeline(phase, core, electrical_inputs, variable_inputs):
    user_id = electrical_inputs.get("user_id", 1)
    project_name = electrical_inputs.get("project_name", "project1")

    insulation_coords = _get_insulation_coords(electrical_inputs, user_id, project_name)

    design_calcs = run_full_calculation(
        phase, core, electrical_inputs, variable_inputs, insulation_coords
    )

    femm_svc = femm_simulation_service()
    femm_svc.get_femm_results_dc(electrical_inputs, variable_inputs, design_calcs, 1)

    femm_results = {
        "femm_loss": femm_svc.femm_loss,
        "inductance": femm_svc.inductance,
        "airgap": femm_svc.airgap,
        "total_coil_loss": femm_svc.total_coil_loss,
    }

    try:
        femm_repo = FemmSimulationValuesRepo()
        femm_repo.insert_femm_values(user_id, project_name, {
            "inductance": femm_svc.inductance,
            "adjusted_airgap": femm_svc.airgap,
            "femm_loss": femm_svc.femm_loss,
            "total_coil_losses": femm_svc.total_coil_loss,
        })
    except Exception as e:
        print(f"Warning: could not save FEMM results to repo: {e}")

    return femm_results


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
