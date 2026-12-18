/* Shared mobile navigation and dismissible feedback. */
document.addEventListener('DOMContentLoaded', () => {
  const toggle = document.querySelector('.nav-toggle');
  const nav = document.querySelector('.main-nav');
  if (toggle && nav) toggle.addEventListener('click', () => {
    const open = nav.classList.toggle('open');
    toggle.setAttribute('aria-expanded', String(open));
  });
  // Homepage: show the selected search form and hide the other two.
  const tabs=document.querySelectorAll('[data-search-tab]');
  const panels=document.querySelectorAll('[data-search-panel]');
  tabs.forEach(tab=>tab.addEventListener('click',()=>{
    tabs.forEach(button=>{
      const selected=button===tab;
      button.classList.toggle('selected',selected);
      button.setAttribute('aria-selected',String(selected));
    });
    panels.forEach(panel=>panel.hidden=panel.dataset.searchPanel!==tab.dataset.searchTab);
  }));
  document.querySelectorAll('.dismiss').forEach(button => {
    button.addEventListener('click', () => button.closest('.alert')?.remove());
  });
});
