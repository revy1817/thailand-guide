'use strict';
(()=>{
const all=s=>Array.from(document.querySelectorAll(s)),cards=all('.place'),regions=all('[data-region]'),moods=all('[data-mood]'),plans=all('.plan');
let last='/sare/all';const read=()=>location.hash.startsWith('#/')?location.hash.slice(1):last;
function apply(){
 const [,raw,filter,id]=read().split('/');
 const region=regions.some(a=>a.dataset.region===raw)?raw:'sare';
 const items=cards.filter(x=>x.dataset.area===region),has=(x,t)=>x.dataset.tags.split(' ').includes(t);
 const target=items.find(x=>x.id==='p-'+id);
 const mood=filter && items.some(x=>has(x,filter)) && (!target||has(target,filter))?filter:'all';
 last='/'+region+'/'+mood;
 for(const a of regions){const on=a.dataset.region===region;a.classList.toggle('on',on);on?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current')}
 for(const a of moods){const t=a.dataset.mood;a.hidden=t!=='all'&&!items.some(x=>has(x,t));a.href='#/'+region+'/'+t;const on=t===mood;a.classList.toggle('on',on);on?a.setAttribute('aria-current','true'):a.removeAttribute('aria-current')}
 for(const x of cards)x.hidden=x.dataset.area!==region||(mood!=='all'&&!has(x,mood));
 for(const p of plans){p.hidden=p.dataset.area!==region}
 document.querySelector('.plans').hidden=mood!=='all'||!plans.some(p=>!p.hidden);
 const n=cards.filter(x=>!x.hidden).length, label=regions.find(a=>a.dataset.region===region).querySelector('b').textContent;
 document.querySelector('#list-title').textContent=(mood==='all'?label:moods.find(a=>a.dataset.mood===mood).textContent)+' · '+n;
 document.querySelector('#count').textContent=label+'. Карточек: '+n;
 document.querySelector('#origin').textContent=region==='chang'?'Восток — мангры и храм, запад — пляж, водопад и смотровая. На юге дорога не замыкается: выбирайте один берег на день.':region==='samet'?'Пешие расстояния в одну сторону от пляжа Вонг Дыан. В жару можно взять сонгтео — местное такси.':'Дорога от общественного парка Банг-Саре. Время за рулём — ориентир без пробок и поиска парковки.';
 const dest=items.find(x=>x.id==='p-'+id&&!x.hidden);
 if(dest&&location.hash.startsWith('#/')){dest.querySelector('details').open=true;requestAnimationFrame(()=>{dest.setAttribute('tabindex','-1');dest.focus({preventScroll:true});dest.scrollIntoView({block:'start'})})}
}
window.addEventListener('hashchange',apply);apply();
})();