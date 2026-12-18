/* Member 3: apply hotel filters immediately when a select changes. */
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.filters select').forEach(select => {
    select.addEventListener('change', () => select.form.requestSubmit());
  });
});
