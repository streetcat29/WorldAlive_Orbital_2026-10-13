'use strict';
// Use only the publisher's fixed citation. Never include a visitor's URL or state.
for (const panel of document.querySelectorAll('[data-citation]')) {
  const button = panel.querySelector('button');
  const status = panel.querySelector('[role="status"]');
  if (!navigator.clipboard?.writeText) continue;
  button.classList.add("quality-button");
  button.hidden = false;
  button.addEventListener('click', async () => {
    try {
      await navigator.clipboard.writeText(panel.querySelector('cite').textContent.trim());
      status.textContent = 'Citation copied.';
    } catch {
      status.textContent = 'Select and copy the citation above.';
    }
  });
}
