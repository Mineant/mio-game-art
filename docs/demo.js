const field = id => document.getElementById(id);
function show(kind, name, summary, icon, count) {
  field('slot').className = kind;
  field('icon').hidden = !icon;
  if (icon) field('icon').src = icon;
  field('count').textContent = count;
  field('item').textContent = name;
  field('details').textContent = summary;
}
field('clear').onclick = () => show('empty', 'Empty slot', 'No icon or count', null, '');
field('swap').onclick = () => show('gem', 'Sea glass', '12 items · Jade rim', 'shard.svg', '12');
field('reset').onclick = () => show('', 'Rose tonic', '6 items · Gold rim', 'flask.svg', '6');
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
