const field = id => document.getElementById(id);
const demo = document.querySelector('#demo video');
const motion = matchMedia('(prefers-reduced-motion: reduce)');
const engines = {
  unity: {
    name: 'Unity', ui: 'Unity uGUI', video: 'editor', label: 'Unity Editor',
    prefix: '', destination: 'a new Unity uGUI scene'
  },
  unreal: {
    name: 'Unreal', ui: 'Unreal UMG', video: 'unreal', label: 'Unreal UMG',
    prefix: 'unreal-', destination: 'a new Unreal UMG Widget Blueprint'
  }
};
const engineButtons = document.querySelectorAll('[data-engine]');

function selectEngine(key) {
  demo.dataset.engineKey = key;
  const engine = engines[key];
  for (const button of engineButtons) {
    button.setAttribute('aria-pressed', String(button.dataset.engine === key));
  }

  const video = `elowen/${engine.video}.mp4`;
  demo.poster = `elowen/${engine.video}.jpg`;
  if (demo.getAttribute('src') !== video) demo.src = video;
  demo.setAttribute('aria-label', `Rebuilding Elowen’s inventory in ${engine.name}`);
  field('video-label').textContent = engine.label + ' · Silent';
  document.querySelector('#demo a').href = video;
  demo.loop = !motion.matches;
  if (!motion.matches) demo.play().catch(() => {});

  const result = field('result');
  const image = result.querySelector('img');
  result.querySelector('a').href = image.src = `elowen/${key}.png`;
  image.alt = `The ranger, equipment, inventory grid and hotbar in ${engine.name}.`;
  result.querySelector('span').textContent = engine.ui;
  for (const shot of document.querySelectorAll('[data-shot]')) {
    shot.src = `elowen/${engine.prefix}${shot.dataset.shot}.png`;
  }
  document.querySelector('#states figcaption span').textContent = engine.name + ' capture';
  field('destination').textContent = engine.destination;
}

function syncEngine() {
  const key = new URL(location.href).searchParams.get('engine') === 'unreal' ? 'unreal' : 'unity';
  if (demo.dataset.engineKey !== key) selectEngine(key);
}
syncEngine();
window.addEventListener('popstate', syncEngine);
for (const button of engineButtons) {
  button.addEventListener('click', () => {
    if (button.getAttribute('aria-pressed') === 'true') return;
    selectEngine(button.dataset.engine);
    if (location.protocol === 'file:') return;
    const current = new URL(location.href);
    current.searchParams.set('engine', button.dataset.engine);
    history.replaceState(null, '', current);
  });
}
motion.addEventListener('change', () => {
  demo.loop = !motion.matches;
  if (motion.matches) demo.pause();
});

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
