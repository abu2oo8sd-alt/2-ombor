const pages=[...document.querySelectorAll('.page')], nav=[...document.querySelectorAll('.nav')];
function showPage(id){pages.forEach(p=>p.classList.toggle('show',p.id===id));nav.forEach(n=>n.classList.toggle('active',n.dataset.page===id));const titles={home:'Loyihangizni biz bilan yarating.',catalog:'Loyihalar katalogi',orders:'Yangi buyurtma',dashboard:'Admin Dashboard',admins:'Adminlar'};document.getElementById('pageTitle').textContent=titles[id]||'AUTOCAD PROJECTS';}
nav.forEach(n=>n.addEventListener('click',()=>showPage(n.dataset.page)));
document.querySelectorAll('[data-go]').forEach(b=>b.addEventListener('click',()=>showPage(b.dataset.go)));
document.getElementById('fullscreen').addEventListener('click',async()=>{try{if(!document.fullscreenElement)await document.documentElement.requestFullscreen();else await document.exitFullscreen()}catch(e){alert('Brauzer fullscreen rejimiga ruxsat bermadi. Tugmani yana bir marta bosing.')}});
document.getElementById('adminToggle').addEventListener('click',()=>document.getElementById('adminDetails').classList.toggle('open'));
document.getElementById('sendOrder').addEventListener('click',()=>{document.getElementById('orderNote').textContent='Demo: buyurtma saqlanmadi. Haqiqiy ishlashi uchun bot/API va Supabase integratsiyasi kerak.';});
