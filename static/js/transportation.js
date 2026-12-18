/* Member 4: swap origin and destination. */
document.addEventListener('DOMContentLoaded', () => {
  const form = document.querySelector('[data-flight-search]');
  const swap = document.querySelector('[data-swap]');
  if (form && swap) swap.addEventListener('click', () => {
    const origin = form.elements.origin;
    const destination = form.elements.destination;
    [origin.value, destination.value] = [destination.value, origin.value];
    form.requestSubmit();
  });
});
