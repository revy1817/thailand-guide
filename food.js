'use strict';
(() => {
  const $ = s => document.querySelector(s), cards = [...document.querySelectorAll('.food-card')];
  const buttons = [...document.querySelectorAll('[data-kind]')], q = $('#q'), month = $('#month');
  const normal = s => s.trim().toLocaleLowerCase('ru').replaceAll('ё','е');
  const index = cards.map(c => normal(c.querySelector('h2').textContent + ' ' + c.querySelector('.say').textContent));
  let kind = 'all';
  function render() {
    const words = normal(q.value).split(/\s+/);
    for (const b of buttons) b.setAttribute('aria-pressed', String(b.dataset.kind === kind));
    $('#month-label').hidden = kind !== 'fruit';
    let shown = 0;
    cards.forEach((c,i) => {
      const ok = (kind === 'all' || c.dataset.groups.split(' ').includes(kind)) &&
        (kind !== 'fruit' || !month.value || c.dataset.months === 'all' || c.dataset.months.split(' ').includes(month.value)) &&
        words.every(word => index[i].includes(word));
      c.hidden = !ok; if (ok) shown++;
    });
    $('#scope').textContent = kind === 'fruit' ? 'Выберите месяц: останутся фрукты с сезонным сбором и те, что обычно продаются круглый год. Это не прогноз наличия на конкретном рынке.' :
      kind === 'fish' || kind === 'seafood' ? 'Это виды рыбы и способы приготовления, не календарь улова. Для заказа на вес уточните цену за всю порцию и готовку.' : '';
    $('#result').textContent = 'Карточек: ' + shown + ' из ' + cards.length;
    $('#empty').hidden = shown !== 0;
  }
  function load() {
    const u = new URL(location.href);
    kind = buttons.some(b => b.dataset.kind === u.searchParams.get('kind')) ? u.searchParams.get('kind') : 'all';
    if (u.searchParams.has('video')) {
      u.searchParams.delete('video');
      history.replaceState(null,'',u);
    }
    q.value = (u.searchParams.get('q') || '').slice(0,100);
    month.value = kind === 'fruit' && /^(?:[1-9]|1[0-2])$/.test(u.searchParams.get('month')) ? u.searchParams.get('month') : '';
    render();
  }
  function save(replace) {
    const u = new URL(location.href);
    for(const [k,v] of [['kind',kind === 'all' ? '' : kind],['q',q.value.trim()],['month',kind === 'fruit' ? month.value : '']])
      if (v) u.searchParams.set(k,v); else u.searchParams.delete(k);
    if(u.href !== location.href) history[replace?'replaceState':'pushState'](null,'',u);
    render();
  }
  buttons.forEach(b => b.addEventListener('click',() => {kind=b.dataset.kind;month.value='';save(false)}));
  month.addEventListener('change',() => save(false));
  q.addEventListener('input',() => save(true));
  $('#clear').addEventListener('click',() => {kind='all';month.value=q.value='';save(false);q.focus()});
  window.addEventListener('popstate',load);
  load();$('#picker').hidden=false;
})();
