(function () {
    'use strict';

    // Redirect to selection if no phase/core chosen (persisted in session)
    if (window.InductorSelection && !window.InductorSelection.hasSelection()) {
        window.location.replace('/');
        return;
    }

    var form = document.getElementById('base-inputs-form');
    var submitBtn = document.getElementById('submit-btn');
    var errorsEl = document.getElementById('form-errors');

    if (!form) return;

    // Show current phase/core selection in banner
    if (window.InductorSelection && window.InductorSelection.hasSelection()) {
        var s = window.InductorSelection.getSelection();
        var summaryEl = document.getElementById('selection-summary');
        var bannerEl = document.getElementById('selection-banner');
        if (summaryEl && bannerEl) {
            summaryEl.textContent = (s.selectedPhase || '').replace(/_/g, ' ') + ' · ' + (s.selectedCore || '').replace(/_/g, ' ');
            bannerEl.classList.remove('hidden');
        }
    }

    function showErrors(messages) {
        if (!errorsEl) return;
        errorsEl.textContent = Array.isArray(messages) ? messages.join('\n') : messages;
        errorsEl.classList.remove('hidden');
    }

    function hideErrors() {
        if (errorsEl) {
            errorsEl.classList.add('hidden');
            errorsEl.textContent = '';
        }
    }

    function collectElectrical() {
        var num = function (id) {
            var el = document.getElementById(id);
            if (!el || el.value === '') return null;
            var n = parseFloat(el.value);
            return Number.isFinite(n) ? n : null;
        };
        var str = function (id) { return (document.getElementById(id) || {}).value || ''; };
        return {
            user_id: parseInt(document.getElementById('user_id') ? document.getElementById('user_id').value : '1', 10) || 1,
            project_name: str('project_name').trim() || 'project',
            inductance: num('inductance'),
            irms: num('irms'),
            frequency: num('frequency'),
            short_term_peak_current: num('short_term_peak_current'),
            continuous_peak_current: num('continuous_peak_current'),
            peak_to_peak_ripple_current: num('peak_to_peak_ripple_current'),
            max_operating_voltage: num('max_operating_voltage'),
            insulation_type: str('insulation_type'),
            isolation_test_voltage: num('isolation_test_voltage'),
            termination_type: str('termination_type'),
            lug_type: str('lug_type'),
            over_voltage_category: str('over_voltage_category'),
            pollution_degree: str('pollution_degree'),
            material_group: str('material_group'),
            corner_angle_code: str('corner_angle_code')
        };
    }

    function collectThermal() {
        var num = function (id) {
            var el = document.getElementById(id);
            return el ? (el.value === '' ? null : parseFloat(el.value)) : null;
        };
        var str = function (id) { return (document.getElementById(id) || {}).value || ''; };
        return {
            air_flow: num('air_flow'),
            max_allow_surface_temp: num('max_allow_surface_temp'),
            cooling_method: str('cooling_method'),
            mounting_arrangement: str('mounting_arrangement'),
            air_flow_direction: str('air_flow_direction')
        };
    }

    form.addEventListener('submit', function (e) {
        e.preventDefault();
        e.stopPropagation();
        hideErrors();
        if (submitBtn) submitBtn.disabled = true;

        var electrical_inputs = collectElectrical();
        var thermal_inputs = collectThermal();

        if (!electrical_inputs.project_name || !electrical_inputs.inductance) {
            showErrors('Project name and inductance are required.');
            if (submitBtn) submitBtn.disabled = false;
            return;
        }

        var apiUrl = '/api/submit-base-inputs';
        fetch(apiUrl, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                electrical_inputs: electrical_inputs,
                thermal_inputs: thermal_inputs
            })
        })
        .then(function (res) { return res.json().then(function (data) { return { ok: res.ok, data: data }; }); })
        .then(function (result) {
            if (!result.ok) {
                showErrors(result.data.errors || result.data.error || 'Submission failed.');
                if (submitBtn) submitBtn.disabled = false;
                return;
            }

            try {
                sessionStorage.setItem('base_electrical_inputs', JSON.stringify(result.data.electrical_inputs || electrical_inputs));
                sessionStorage.setItem('base_thermal_inputs', JSON.stringify(result.data.thermal_inputs || thermal_inputs));
            } catch (err) {
                console.warn('sessionStorage failed', err);
            }
            window.location.replace('/design');
        })
        .catch(function (err) {
            showErrors('Network error: ' + (err.message || 'Unknown'));
            if (submitBtn) submitBtn.disabled = false;
        });
    });
})();
