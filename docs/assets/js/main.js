'use strict';
document.documentElement.classList.add('js');
const menu = document.querySelector('.menu');
const nav = document.querySelector('nav');
function toggleMenu(open) {
  nav.classList.toggle('open',open);
  menu.setAttribute('aria-expanded',String(open));
}
menu.onclick = () => toggleMenu(!nav.classList.contains('open'));
nav.onclick = () => toggleMenu(false);
const links = [...nav.querySelectorAll('a')];
function track() {
  const active = links.filter(a => document.querySelector(a.hash).getBoundingClientRect().top <= 120).pop() || links[0];
  links.forEach(a => a === active ? a.setAttribute('aria-current','location') : a.removeAttribute('aria-current'));
}
window.addEventListener('scroll',track,{passive:true});
const tabs = [...document.querySelectorAll('.tabs button')];
function select(button) {
  tabs.forEach(tab => {
    tab.setAttribute('aria-pressed',String(tab===button));
    document.getElementById(tab.getAttribute('aria-controls')).hidden = tab !== button;
  });
  track();
}
tabs.forEach(tab => tab.onclick = () => select(tab));
select(tabs[0]);
const modal = document.querySelector('dialog');
const viewer = modal.querySelector('.viewer');
const image = viewer.querySelector('img');
const zoom = document.querySelector('#zoom');
function resize(big) {
  viewer.classList.toggle('zoom',big);
  zoom.textContent = big ? 'Reducir' : 'Aumentar';
  viewer.scrollTo(0,0);
}
document.querySelectorAll('.expand').forEach(link => {
  link.onclick = event => {
    if (!modal.showModal) return;
    event.preventDefault();
    image.src = link.href;
    image.alt = link.closest('figure').querySelector('img').alt;
    modal.showModal();
    resize(false);
  };
});
zoom.onclick = () => resize(!viewer.classList.contains('zoom'));
document.querySelector('#close').onclick = () => modal.close();
modal.onclick = event => { if (event.target === modal) modal.close(); };
document.addEventListener('keydown',event => { if (event.key === 'Escape') toggleMenu(false); });
