const demo = document.querySelector('#demo video');
const motion = matchMedia('(prefers-reduced-motion: reduce)');
if (!motion.matches) {
  demo.loop = true;
  demo.play().catch(() => {});
}
motion.addEventListener('change', () => {
  demo.loop = !motion.matches;
  if (motion.matches) demo.pause();
});

const field = id => document.getElementById(id);
field('copy').onclick = async () => {
  try {
    await navigator.clipboard.writeText(field('cmd').textContent);
    field('copy').textContent = 'Copied';
  } catch {
    const range = document.createRange();
    range.selectNodeContents(field('cmd'));
    window.getSelection().removeAllRanges();
    window.getSelection().addRange(range);
    field('copy').textContent = 'Selected';
  }
};

const descriptions = {
  filled: 'Six potions',
  empty: 'Empty slot · frame intact',
  replaced: 'Twelve amethysts'
};
const stateButtons = document.querySelectorAll('[data-state]');
for (const button of stateButtons) {
  button.addEventListener('click', () => {
    const state = button.dataset.state;
    for (const shot of document.querySelectorAll('[data-shot]')) {
      shot.hidden = shot.dataset.shot !== state;
    }
    for (const option of stateButtons) {
      option.setAttribute('aria-pressed', String(option === button));
    }
    document.querySelector('#states figcaption').firstChild.textContent = descriptions[state] + ' ';
  });
}
