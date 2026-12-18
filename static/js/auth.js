/* Member 1: password visibility and confirmation feedback. */
document.addEventListener('DOMContentLoaded', () => {
  const show = document.querySelector('[data-show-password]');
  if (show) show.addEventListener('change', () => {
    document.querySelectorAll('input[name="password"],input[name="confirm_password"]').forEach(input => {
      input.type = show.checked ? 'text' : 'password';
    });
  });
  const form = document.querySelector('[data-register]');
  if (form) {
    const password = form.elements.password;
    const confirm = form.elements.confirm_password;
    const validate = () => confirm.setCustomValidity(confirm.value && confirm.value !== password.value ? 'Passwords do not match.' : '');
    password.addEventListener('input', validate);
    confirm.addEventListener('input', validate);
  }
});
