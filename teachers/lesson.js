'use strict';
document.querySelectorAll('button[data-print]').forEach(button => {
  button.hidden = false;
  button.addEventListener('click', () => {
    document.body.dataset.print = button.dataset.print;
    window.print();
  });
});
window.addEventListener('afterprint', () => delete document.body.dataset.print);
