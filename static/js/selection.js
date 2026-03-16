(function () {
    'use strict';

    var phaseBtns = document.querySelectorAll('.selection-phase-btn');
    var coreSection = document.getElementById('core-section');
    var coreBtns = document.querySelectorAll('.selection-core-btn');

    var selectedPhase = null;

    function setPhaseActive(phase) {
        selectedPhase = phase;
        phaseBtns.forEach(function (btn) {
            var isActive = btn.getAttribute('data-phase') === phase;
            btn.classList.toggle('border-[#00A388]', isActive);
            btn.classList.toggle('bg-teal-50', isActive);
            btn.classList.toggle('border-gray-200', !isActive);
        });
        if (coreSection) {
            coreSection.classList.remove('hidden');
        }
    }

    function setCoreActive(core) {
        coreBtns.forEach(function (btn) {
            var isActive = btn.getAttribute('data-core') === core;
            btn.classList.toggle('border-[#00A388]', isActive);
            btn.classList.toggle('bg-teal-50', isActive);
            btn.classList.toggle('border-gray-200', !isActive);
        });
    }

    phaseBtns.forEach(function (btn) {
        btn.addEventListener('click', function () {
            var phase = btn.getAttribute('data-phase');
            if (!phase) return;
            setPhaseActive(phase);
            setCoreActive(null);
        });
    });

    coreBtns.forEach(function (btn) {
        btn.addEventListener('click', function () {
            var core = btn.getAttribute('data-core');
            if (!core || !selectedPhase) return;
            setCoreActive(core);
            if (window.InductorSelection) {
                window.InductorSelection.setSelection(selectedPhase, core);
            }
            window.location.href = '/inputs';
        });
    });

    // Optional: if selection already exists, show it (e.g. user navigated back to change)
    if (window.InductorSelection && window.InductorSelection.hasSelection()) {
        var s = window.InductorSelection.getSelection();
        setPhaseActive(s.selectedPhase);
        setCoreActive(s.selectedCore);
    }
})();
