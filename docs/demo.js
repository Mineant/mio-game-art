const $ = selector => document.querySelector(selector);
const names = {unity:'Unity',unreal:'Unreal',godot:'Godot'};
const systems = {unity:'Unity uGUI',unreal:'Unreal UMG',godot:'Godot Control'};
const states = ['filled','empty','replaced'];
const requested = new URL(location.href).searchParams.get('engine');
let engine = Object.hasOwn(names, requested) ? requested : 'unity';
let concept = requested === 'concept';
let index = 0;
let comparing = !concept && new URL(location.href).searchParams.has('compare');
const split = $('#split');
function showSplit(){
  $('#overlay img').style.clipPath = split.value === '100' ? 'none' : '';
  $('#overlay').style.setProperty('--split', split.value + '%');
}
split.oninput = showSplit;
showSplit();
$('#compare').onclick = () => {
  comparing = !comparing;
  concept = false;
  render();
  if(comparing) split.focus({preventScroll:true});
};
function render(){
  const key = concept ? 'concept' : engine;
  const path = 'skywhale/' + (concept ? 'concept' : engine+'-'+states[index]) + '.webp';
  $('#shot').src = $('#full').href = path;
  const label = concept ? 'ImageGen concept' : systems[engine];
  $('#shot').alt = 'Skywhale Compass · '+label+(concept?'':' · second slot '+states[index]);
  $('#overlay').hidden = !comparing;
  $('#compare').setAttribute('aria-pressed', comparing);
  $('#source').textContent = comparing ? 'Concept ↔ '+label+' · Drag to compare' : label+' · 1672 × 941';
  $('#full').setAttribute('aria-label','Open '+label+' at full size');
  $('.zoom').style.backgroundImage = 'url(skywhale/'+engine+'-'+states[index]+'.webp)';
  $('#state').textContent = systems[engine]+'  /  '+['18 feathers','Empty slot','12 ember shards'][index];
  $('#cycle').textContent = ['Remove feather','Add ember shards','Restore feather'][index];
  $('#reset').disabled = !index && !concept;
  document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.mode===key));
  document.querySelectorAll('[data-engine]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.engine===engine));
  const video = $('video');
  if(video.dataset.key!==engine){
    video.dataset.key = engine;
    $('#potion').replaceChildren(...states.map(state=>{
      const card = document.createElement('div');
      const img = new Image();
      img.src = 'elowen/'+(engine==='unity'?'':engine+'-')+state+'.png';
      img.alt = systems[engine]+' potion slot, '+state;
      card.append(img,state);
      return card;
    }));
    const prefix = 'elowen/'+(engine==='unity'?'editor':engine);
    video.poster = prefix+'.jpg';
    video.src = prefix+'.mp4';
    $('#native').href = 'elowen/'+engine+'.png';
    $('#native').textContent = names[engine]+' capture ↗';
    $('#guide').href = 'https://github.com/Mineant/mio-game-art/blob/main/ui/references/'+engine+'.md';
    $('#guide').textContent = names[engine]+' setup ↗';
  }
  const url = new URL(location.href);
  url.searchParams.set('engine',key);
  if(comparing) url.searchParams.set('compare','1');
  else url.searchParams.delete('compare');
  history.replaceState(null,'',url);
}
document.querySelectorAll('[data-engine],[data-mode]').forEach(b=>b.onclick=()=>{
  const key = b.dataset.engine || b.dataset.mode;
  concept = key==='concept';
  if(!concept) engine = key;
  else comparing=false;
  render();
});
$('#cycle').onclick=()=>{concept=false;comparing=false;index=(index+1)%3;render()};
$('#reset').onclick=()=>{concept=false;comparing=false;index=0;render()};
render();
