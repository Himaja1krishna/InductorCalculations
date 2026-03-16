(function () {
    'use strict';

    var STORAGE_ELECTRICAL = 'base_electrical_inputs';
    var STORAGE_THERMAL = 'base_thermal_inputs';

    var noBaseData = document.getElementById('no-base-data');
    var designContent = document.getElementById('design-content');
    var layoutInitial = document.getElementById('layout-initial');
    var layoutCalculated = document.getElementById('layout-calculated');
    var formErrors = document.getElementById('form-errors');
    var loading = document.getElementById('loading');
    var femLoading = document.getElementById('fem-loading');
    var recalcBtn = document.getElementById('recalc-btn');
    var runFemBtn = document.getElementById('run-fem-btn');

    var isCalculated = false;
    var variableFormWrapper = document.getElementById('variable-form-wrapper');
    var initialFormSlot = document.getElementById('initial-form-slot');
    var sidebarFormSlot = document.getElementById('sidebar-form-slot');

    var DESIGN_CALC_KEYS = [
        'overall_typical_cond_area', 'overall_conductor_thickness', 'overall_conductor_width',
        'allowed_max_flux_density', 'mass_without_clamps', 'coil_height',
        'corner_dimension_per_side', 'flat_depth_surface_per_side', 'flat_width_surface_per_side',
        'length_coil_femm', 'bobbin_plate_thickness'
    ];

    // ── Field definitions per phase/core combo ──
    // Each entry: { id, label, type, step?, options? }
    var COMMON_FIELDS = [
        { id: 'core',              label: 'Core',               type: 'text' },
        { id: 'cond',              label: 'Conductor',          type: 'text' },
        { id: 'condInParallel_t',  label: 'Parallel (t)',       type: 'number', group: 'pair' },
        { id: 'condInParallel_w',  label: 'Parallel (w)',       type: 'number', group: 'pair' },
    ];

    var KOOL_BLOCK_FIELDS = [
        { id: 'blocks_in_width',   label: 'Blocks in Width',    type: 'number', group: 'quad-a' },
        { id: 'blocks_in_depth',   label: 'Blocks in Depth',    type: 'number', group: 'quad-a' },
        { id: 'blocks_in_length',  label: 'Blocks in Length',   type: 'number', group: 'quad-b' },
        { id: 'blocks_in_height',  label: 'Blocks in Height',   type: 'number', group: 'quad-b' },
    ];

    var STACKS_FIELD   = { id: 'no_of_stacks',    label: 'No. of Stacks',       type: 'number', group: 'stack-layer' };
    var LAYERS_FIELD   = { id: 'no_of_layers',     label: 'No. of Layers',       type: 'number', group: 'stack-layer' };
    var FLUX_FIELD     = { id: 'flux_density',     label: 'Flux Density (T)',     type: 'number', step: 'any' };
    var CORE_TYPE_FIELD = { id: 'core_type', label: 'Core Type', type: 'select',
        options: [{ value: 'core type', text: 'Core Type' }, { value: 'shell type', text: 'Shell Type' }] };
    var SERIES_PAR_FIELD = { id: 'series_parallel', label: 'Series / Parallel', type: 'select',
        options: [{ value: 'series', text: 'Series' }, { value: 'parallel', text: 'Parallel' }] };
    var CONDUCTOR_MAT_FIELD = { id: 'conductor_material', label: 'Conductor Material', type: 'select',
        options: [{ value: 'copper', text: 'Copper' }, { value: 'aluminium', text: 'Aluminium' }] };
    var SPLIT_FIELD = { id: 'split', label: 'Split', type: 'number' };

    function getFieldsForSelection(phase, core) {
        var fields = COMMON_FIELDS.slice();
        var isKool = core && core.toLowerCase().indexOf('kool') !== -1;
        var is3ph  = phase && phase.indexOf('3') !== -1;

        if (isKool) {
            fields = fields.concat(KOOL_BLOCK_FIELDS);
        }
        if (!(is3ph && isKool)) {
            fields.push(STACKS_FIELD);
        }
        fields.push(LAYERS_FIELD);
        fields.push(FLUX_FIELD);
        if (!is3ph) {
            fields.push(CORE_TYPE_FIELD);
            fields.push(SERIES_PAR_FIELD);
        }
        fields.push(CONDUCTOR_MAT_FIELD);
        fields.push(SPLIT_FIELD);
        return fields;
    }

    function buildFormFields(container, fields, defaults) {
        container.innerHTML = '';
        var currentGroup = null;
        var groupDiv = null;

        fields.forEach(function (f) {
            var wrapper;
            if (f.group) {
                var isNewGroup = f.group !== currentGroup;
                if (isNewGroup) {
                    currentGroup = f.group;
                    groupDiv = document.createElement('div');
                    groupDiv.className = 'grid grid-cols-2 gap-3';
                    container.appendChild(groupDiv);
                }
                wrapper = document.createElement('div');
                groupDiv.appendChild(wrapper);
            } else {
                currentGroup = null;
                groupDiv = null;
                wrapper = document.createElement('div');
                container.appendChild(wrapper);
            }

            var label = document.createElement('label');
            label.className = 'form-label-design';
            label.setAttribute('for', f.id);
            label.textContent = f.label;
            wrapper.appendChild(label);

            var defVal = defaults && defaults[f.id] != null ? defaults[f.id] : '';

            if (f.type === 'select' && f.options) {
                var sel = document.createElement('select');
                sel.className = 'input-field-design';
                sel.id = f.id;
                f.options.forEach(function (opt) {
                    var o = document.createElement('option');
                    o.value = opt.value;
                    o.textContent = opt.text;
                    if (String(defVal) === String(opt.value)) o.selected = true;
                    sel.appendChild(o);
                });
                wrapper.appendChild(sel);
            } else {
                var inp = document.createElement('input');
                inp.className = 'input-field-design';
                inp.type = f.type || 'text';
                inp.id = f.id;
                if (f.step) inp.step = f.step;
                inp.value = defVal;
                wrapper.appendChild(inp);
            }
        });
    }

    // Track which field IDs are currently rendered
    var activeFieldIds = [];

    function setCalculated(calculated) {
        isCalculated = !!calculated;
        if (layoutInitial) layoutInitial.classList.toggle('hidden', isCalculated);
        if (layoutCalculated) layoutCalculated.classList.toggle('hidden', !isCalculated);
        if (variableFormWrapper && initialFormSlot && sidebarFormSlot) {
            if (isCalculated) {
                sidebarFormSlot.appendChild(variableFormWrapper);
            } else {
                initialFormSlot.appendChild(variableFormWrapper);
            }
        }
    }

    function getBaseElectrical() {
        try { var raw = sessionStorage.getItem(STORAGE_ELECTRICAL); return raw ? JSON.parse(raw) : null; }
        catch (e) { return null; }
    }

    function getBaseThermal() {
        try { var raw = sessionStorage.getItem(STORAGE_THERMAL); return raw ? JSON.parse(raw) : null; }
        catch (e) { return null; }
    }

    function getVariableInputs() {
        var result = {};
        activeFieldIds.forEach(function (id) {
            var el = document.getElementById(id);
            if (!el) return;
            if (el.tagName === 'SELECT') {
                result[id] = el.value;
            } else if (el.type === 'number') {
                var v = el.value;
                if (v === '') { result[id] = null; return; }
                result[id] = (id === 'flux_density') ? parseFloat(v) : parseInt(v, 10);
            } else {
                result[id] = el.value;
            }
        });
        if (result.split == null) result.split = 1;
        return result;
    }

    function showError(msg) {
        if (formErrors) {
            formErrors.textContent = Array.isArray(msg) ? msg.join('\n') : msg;
            formErrors.classList.remove('hidden');
        }
    }

    function hideError() {
        if (formErrors) {
            formErrors.classList.add('hidden');
            formErrors.textContent = '';
        }
    }

    function setLoading(on) {
        if (loading) loading.classList.toggle('hidden', !on);
        if (recalcBtn) recalcBtn.disabled = on;
        if (runFemBtn) runFemBtn.disabled = on;
    }

    function setFemLoading(on) {
        if (femLoading) femLoading.classList.toggle('hidden', !on);
        if (runFemBtn) runFemBtn.disabled = on;
        if (recalcBtn) recalcBtn.disabled = on;
    }

    function escapeHtml(s) {
        var div = document.createElement('div');
        div.textContent = s;
        return div.innerHTML;
    }

    function formatKey(key) {
        return key.replace(/_/g, ' ').replace(/\b\w/g, function (c) { return c.toUpperCase(); });
    }

    function renderKeyValueTable(containerId, data) {
        var wrap = document.getElementById(containerId);
        if (!wrap) return;
        var tbody = wrap.querySelector('.design-result-table tbody') || wrap.querySelector('table tbody');
        if (!tbody) return;
        tbody.innerHTML = '';
        if (!data || typeof data !== 'object') return;
        var entries = Object.entries(data).filter(function (kv) { return kv[0] !== 'db' && !kv[0].startsWith('_'); });
        entries.forEach(function (kv) {
            var key = kv[0], value = kv[1];
            var tr = document.createElement('tr');
            var valStr = value === null || value === undefined ? '' : String(value);
            tr.innerHTML = '<td class="cell-label py-2 px-3">' + escapeHtml(formatKey(key)) +
                '</td><td class="cell-value py-2 px-3">' + escapeHtml(valStr) + '</td>';
            tbody.appendChild(tr);
        });
    }

    function showResultCard(cardId, show) {
        var card = document.getElementById(cardId);
        if (card) card.classList.toggle('hidden', !show);
    }

    window.toggleBody = function (targetId) {
        var body = document.getElementById(targetId);
        if (!body) return;
        var card = body.closest('[id^="result-"]');
        body.classList.toggle('hidden');
        if (card) {
            var chevron = card.querySelector('.result-chevron');
            if (chevron) chevron.innerHTML = body.classList.contains('hidden') ? '&#9654;' : '&#9660;';
        }
    };

    document.querySelectorAll('.copy-btn').forEach(function (btn) {
        btn.addEventListener('click', function (e) {
            e.stopPropagation();
            var targetId = btn.getAttribute('data-copy');
            var wrap = targetId ? document.getElementById(targetId) : null;
            var tbody = wrap ? wrap.querySelector('table tbody') : null;
            if (!tbody) return;
            var lines = Array.from(tbody.querySelectorAll('tr')).map(function (tr) {
                var cells = tr.querySelectorAll('td');
                return (cells[0] && cells[1]) ? (cells[0].textContent.trim() + '\t' + cells[1].textContent.trim()) : '';
            }).filter(Boolean);
            var text = lines.join('\n');
            if (navigator.clipboard && navigator.clipboard.writeText) {
                navigator.clipboard.writeText(text).then(function () {
                    btn.textContent = 'Copied!';
                    setTimeout(function () { btn.textContent = 'Copy'; }, 1500);
                });
            }
        });
    });

    function buildPayload() {
        var electrical = getBaseElectrical();
        var thermal = getBaseThermal();
        var variable = getVariableInputs();
        var sel = window.InductorSelection ? window.InductorSelection.getSelection() : {};
        return {
            user_id: electrical ? (electrical.user_id || 1) : 1,
            project_name: electrical ? (electrical.project_name || 'project') : 'project',
            selected_phase: sel.selectedPhase || '',
            selected_core: sel.selectedCore || '',
            electrical_inputs: electrical,
            variable_inputs: variable,
            thermal_inputs: thermal
        };
    }

    function recalculate() {
        var electrical = getBaseElectrical();
        if (!electrical) {
            showError('Missing base inputs. Complete Step 1 first.');
            return;
        }
        hideError();
        setLoading(true);

        var payload = buildPayload();

        fetch('/api/dashboard', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        })
        .then(function (res) { return res.json().then(function (data) { return { ok: res.ok, data: data }; }); })
        .then(function (result) {
            if (!result.ok) {
                showError(result.data.error || result.data.errors || 'Calculation failed');
                return;
            }
            var data = result.data;

            if (data.design_calculations) {
                var filtered = {};
                DESIGN_CALC_KEYS.forEach(function (k) {
                    if (Object.prototype.hasOwnProperty.call(data.design_calculations, k)) {
                        filtered[k] = data.design_calculations[k];
                    }
                });
                renderKeyValueTable('result-design-calc-body', filtered);
                showResultCard('result-design-calc', true);
            }
            if (data.thermal_analysis) {
                renderKeyValueTable('result-thermal-body', data.thermal_analysis);
                showResultCard('result-thermal', true);
            }
            if (data.energy_values) {
                renderKeyValueTable('result-energy-body', data.energy_values);
                showResultCard('result-energy', true);
            }
            if (data.test_conditions) {
                renderKeyValueTable('result-test-body', data.test_conditions);
                showResultCard('result-test', true);
            }

            setCalculated(true);
        })
        .catch(function (err) {
            showError('Network error: ' + (err.message || 'Unknown'));
        })
        .finally(function () {
            setLoading(false);
        });
    }

    function runFem() {
        var electrical = getBaseElectrical();
        if (!electrical) {
            showError('Missing base inputs. Complete Step 1 first.');
            return;
        }
        hideError();
        setFemLoading(true);

        var payload = buildPayload();

        fetch('/api/run-fem', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        })
        .then(function (res) { return res.json().then(function (data) { return { ok: res.ok, data: data }; }); })
        .then(function (result) {
            if (!result.ok) {
                showError(result.data.error || result.data.errors || 'FEMM run failed');
                return;
            }
            renderKeyValueTable('result-fem-body', result.data);
            showResultCard('result-fem', true);
        })
        .catch(function (err) {
            showError('Network error: ' + (err.message || 'Unknown'));
        })
        .finally(function () {
            setFemLoading(false);
        });
    }

    if (recalcBtn) recalcBtn.addEventListener('click', recalculate);
    if (runFemBtn) runFemBtn.addEventListener('click', runFem);

    (function init() {
        var hasBase = !!getBaseElectrical();
        if (noBaseData) noBaseData.classList.toggle('hidden', hasBase);
        if (designContent) designContent.classList.toggle('hidden', !hasBase);
        setCalculated(false);

        if (!hasBase) return;

        var sel = window.InductorSelection ? window.InductorSelection.getSelection() : {};
        var phase = sel.selectedPhase || '';
        var core  = sel.selectedCore  || '';
        var fields = getFieldsForSelection(phase, core);
        activeFieldIds = fields.map(function (f) { return f.id; });

        var slot = document.getElementById('variable-fields-slot');
        if (!slot) return;

        var qs = 'phase=' + encodeURIComponent(phase) + '&core=' + encodeURIComponent(core);
        fetch('/api/variable-defaults?' + qs)
            .then(function (r) { return r.json(); })
            .then(function (defaults) {
                buildFormFields(slot, fields, defaults);
            })
            .catch(function () {
                buildFormFields(slot, fields, {});
            });
    })();
})();
