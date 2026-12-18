/* Member 2: automatically apply the tour price sort. Search works without JS. */
document.addEventListener('DOMContentLoaded', () => {
  const sort = document.querySelector('.filters select[name="sort"]');
  if (sort) sort.addEventListener('change', () => sort.form.requestSubmit());
});
