/**
 * MIRA — Health Prediction System
 * Client-side utilities
 */

/**
 * Show the delete-confirmation modal for a given patient.
 * @param {number} patientId
 * @param {string} patientName
 */
function confirmDelete(patientId, patientName) {
  const nameEl = document.getElementById('deletePatientName');
  const formEl = document.getElementById('deleteForm');

  if (!nameEl || !formEl) return;

  nameEl.textContent = patientName;
  formEl.action = `/patients/${patientId}/delete`;

  const modal = new bootstrap.Modal(document.getElementById('deleteModal'));
  modal.show();
}

/**
 * Enforce max="today" on all date-of-birth inputs at runtime
 * (guards against cached pages with a stale date).
 */
document.addEventListener('DOMContentLoaded', () => {
  const today = new Date().toISOString().split('T')[0];
  document.querySelectorAll('input[name="date_of_birth"]').forEach(el => {
    el.max = today;
  });
});
