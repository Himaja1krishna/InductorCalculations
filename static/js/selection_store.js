/**
 * Session-scoped selection state: selectedPhase and selectedCore.
 * Persists in sessionStorage so downstream pages (Base Inputs, Design) can read it.
 */
(function () {
    'use strict';

    var STORAGE_KEY = 'inductor_selection';

    function getSelection() {
        try {
            var raw = sessionStorage.getItem(STORAGE_KEY);
            if (!raw) return { selectedPhase: null, selectedCore: null };
            var data = JSON.parse(raw);
            return {
                selectedPhase: data.selectedPhase || null,
                selectedCore: data.selectedCore || null
            };
        } catch (e) {
            return { selectedPhase: null, selectedCore: null };
        }
    }

    function setSelection(selectedPhase, selectedCore) {
        try {
            sessionStorage.setItem(STORAGE_KEY, JSON.stringify({
                selectedPhase: selectedPhase,
                selectedCore: selectedCore
            }));
            return true;
        } catch (e) {
            return false;
        }
    }

    window.InductorSelection = {
        getSelection: getSelection,
        setSelection: setSelection,
        getSelectedPhase: function () { return getSelection().selectedPhase; },
        getSelectedCore: function () { return getSelection().selectedCore; },
        hasSelection: function () {
            var s = getSelection();
            return !!(s.selectedPhase && s.selectedCore);
        }
    };
})();
