const menuToggle=document.getElementById('menuToggle');
const mainNav=document.getElementById('mainNav');
const toast=document.getElementById('toast');
menuToggle.addEventListener('click',()=>{const open=mainNav.classList.toggle('open');menuToggle.setAttribute('aria-expanded',String(open));menuToggle.textContent=open?'×':'☰';});
document.querySelectorAll('.main-nav a').forEach(a=>a.addEventListener('click',()=>{mainNav.classList.remove('open');menuToggle.setAttribute('aria-expanded','false');menuToggle.textContent='☰';}));
document.querySelectorAll('[data-modal]').forEach(button=>button.addEventListener('click',()=>{const modal=document.getElementById(button.dataset.modal);modal.classList.add('open');document.body.style.overflow='hidden';const input=modal.querySelector('input');if(input)setTimeout(()=>input.focus(),40);}));
function closeModal(modal){modal.classList.remove('open');document.body.style.overflow='';}
document.querySelectorAll('.modal-backdrop').forEach(modal=>{modal.querySelector('.modal-close').addEventListener('click',()=>closeModal(modal));modal.addEventListener('click',e=>{if(e.target===modal)closeModal(modal);});});
document.addEventListener('keydown',e=>{if(e.key==='Escape')document.querySelectorAll('.modal-backdrop.open').forEach(closeModal);});
document.querySelectorAll('.demo-form').forEach(form=>form.addEventListener('submit',e=>{e.preventDefault();form.querySelector('.form-feedback').textContent='Thank you! This demo form is ready to connect to the SSSC membership system.';form.reset();}));
function showToast(message){toast.textContent=message;toast.classList.add('show');clearTimeout(showToast.timer);showToast.timer=setTimeout(()=>toast.classList.remove('show'),2400);}
document.getElementById('copyEmail').addEventListener('click',async()=>{try{await navigator.clipboard.writeText('info@sssc.org');showToast('Email address copied.');}catch{showToast('Email: info@sssc.org');}});
document.getElementById('year').textContent=new Date().getFullYear();
const sections=document.querySelectorAll('main section[id]');
const links=document.querySelectorAll('.nav-link');
const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{if(entry.isIntersecting)links.forEach(link=>link.classList.toggle('active',link.getAttribute('href')==='#'+entry.target.id));}),{rootMargin:'-35% 0px -55% 0px'});
sections.forEach(section=>observer.observe(section));