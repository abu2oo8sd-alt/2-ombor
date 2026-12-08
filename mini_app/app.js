const tg=window.Telegram?.WebApp;
tg?.ready();
tg?.expand();
// Keep the layout in sync with Telegram's changing viewport (keyboard/expand).
function syncTelegramViewport(){
  const h = tg?.viewportHeight || window.innerHeight;
  document.documentElement.style.setProperty("--tg-viewport-height", `${h}px`);
}
syncTelegramViewport();
tg?.onEvent?.("viewportChanged", syncTelegramViewport);
window.addEventListener("resize", syncTelegramViewport, {passive:true});
const initData=tg?.initData||"";
const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
const categories=[
 {id:"building",icon:"⌂",uz:"Bino va inshootlar",ru:"Здания и сооружения",en:"Buildings",values:["🏠 Uy","🏢 Ofis","🏫 Maktab va bog‘cha","🛍 Savdo markazi","🏗 Boshqa binolar","☕ Kichik kafelar"]},
 {id:"interior",icon:"▤",uz:"Interyer va mebel",ru:"Интерьер и мебель",en:"Interior & furniture",values:["🛋 Interyer dizayn","🪑 Mebel chizmalari"]},
 {id:"infra",icon:"⌁",uz:"Infratuzilma",ru:"Инфраструктура",en:"Infrastructure",values:["🛣 Yo‘l va ko‘prik","🚏 Aqlli bekatlar","⚡ Elektr chizmalari"]},
 {id:"structure",icon:"▧",uz:"Konstruksiya",ru:"Конструкции",en:"Structures",values:["🧱 Konstruksiya va fundament"]},
 {id:"landscape",icon:"♧",uz:"Landshaft va maxsus",ru:"Ландшафт и спецпроекты",en:"Landscape & special",values:["🌳 Landshaft dizayn","🚗 Avtomobillar","🚜 Ferma va chorvachilik loyihalari"]},
 {id:"materials",icon:"▱",uz:"Tayyor materiallar",ru:"Готовые материалы",en:"Ready materials",values:["📐 Tayyor shablonlar","🎨 Hatch va teksturalar"]}
];
const subcategoryLabels={
 uz:["🏠 Uy","🏢 Ofis","🛋 Interyer dizayn","🏫 Maktab va bog‘cha","🛍 Savdo markazi","🛣 Yo‘l va ko‘prik","🏗 Boshqa binolar","☕ Kichik kafelar","🚏 Aqlli bekatlar","🚗 Avtomobillar","⚡ Elektr chizmalari","🧱 Konstruksiya va fundament","🪑 Mebel chizmalari","🌳 Landshaft dizayn","📐 Tayyor shablonlar","🎨 Hatch va teksturalar","🚜 Ferma va chorvachilik loyihalari"],
 ru:["🏠 Дом","🏢 Офис","🛋 Дизайн интерьера","🏫 Школа и детский сад","🛍 Торговый центр","🛣 Дороги и мосты","🏗 Другие здания","☕ Небольшие кафе","🚏 Умные остановки","🚗 Автомобили","⚡ Электрические схемы","🧱 Конструкции и фундамент","🪑 Чертежи мебели","🌳 Ландшафтный дизайн","📐 Готовые шаблоны","🎨 Штриховки и текстуры","🚜 Фермы и животноводство"],
 en:["🏠 House","🏢 Office","🛋 Interior design","🏫 School and kindergarten","🛍 Shopping mall","🛣 Roads and bridges","🏗 Other buildings","☕ Small cafes","🚏 Smart bus stops","🚗 Vehicles","⚡ Electrical drawings","🧱 Structures and foundations","🪑 Furniture drawings","🌳 Landscape design","📐 Ready templates","🎨 Hatches and textures","🚜 Farm and livestock projects"]
};
const dict={
 uz:{navigation:"NAVIGATSIYA",home:"Bosh sahifa",catalog:"Loyihalar katalogi",newOrder:"Buyurtma berish",management:"BOSHQARUV",dashboard:"Admin paneli",manageProjects:"Loyihalarni boshqarish",manageOrders:"Buyurtmalar",admins:"Adminlar",secure:"Xavfsiz ulanish",premium:"PREMIUM PROJECT STUDIO",heroTitle:'G‘oyangizni <em>loyihaga aylantiramiz.</em>',heroText:"Arxitektura, chizmachilik, interyer va 3D vizualizatsiya xizmatlari.",startOrder:"YANGI BUYURTMA ↗",services:"XIZMATLAR",directions:"Yo‘nalishlar",sixCategories:"6 ta asosiy kategoriya",phone:"Telefon raqamingiz",service:"Xizmat yo‘nalishi",budget:"Taxminiy byudjet",description:"Loyiha haqida",sendRequest:"SO‘ROV YUBORISH ↗",projectTitle:"Loyiha nomi",category:"Kategoriya",file:"DWG / PDF / ZIP fayl",upload:"LOYIHANI YUKLASH",addAdmin:"ADMIN QO‘SHISH",loading:"Yuklanmoqda...",search:"Qidirish...",empty:"Hozircha loyihalar yo‘q.",download:"YUKLAB OLISH",sent:"Buyurtmangiz yuborildi!",error:"Xatolik yuz berdi.",noAuth:"Mini App'ni Telegram ichidan oching.",statsOrders:"BUYURTMALAR",statsProjects:"LOYIHALAR",statsUsers:"FOYDALANUVCHILAR",statsAdmins:"ADMINLAR",statusNew:"Yangi",statusTaken:"Qabul qilingan",statusProgress:"Jarayonda",statusDone:"Yakunlangan",take:"Qabul qilish",delete:"O‘chirish",added:"Admin qo‘shildi",adminId:"Telegram ID",noAdmins:"Adminlar topilmadi.",completedPortfolio:"Yakunlangan loyihalar",portfolioHint:"Namuna raqamini buyurtmada ko‘rsating",referenceNumber:"Namuna raqami (ixtiyoriy)",previewImage:"Loyiha ko‘rinishi uchun rasm (JPG, PNG, WEBP)",markCompleted:"Yakunlangan loyihalar albomiga qo‘shish",sample:"NAMUNA"},
 ru:{navigation:"НАВИГАЦИЯ",home:"Главная",catalog:"Каталог проектов",newOrder:"Оформить заказ",management:"УПРАВЛЕНИЕ",dashboard:"Панель администратора",manageProjects:"Управление проектами",manageOrders:"Заказы",admins:"Администраторы",secure:"Защищённое соединение",premium:"ПРЕМИАЛЬНАЯ СТУДИЯ ПРОЕКТОВ",heroTitle:'Превращаем <em>идеи в проекты.</em>',heroText:"Архитектура, черчение, интерьер и 3D-визуализация.",startOrder:"НОВЫЙ ЗАКАЗ ↗",services:"УСЛУГИ",directions:"Направления",sixCategories:"6 основных категорий",phone:"Ваш телефон",service:"Тип услуги",budget:"Примерный бюджет",description:"О проекте",sendRequest:"ОТПРАВИТЬ ЗАПРОС ↗",projectTitle:"Название проекта",category:"Категория",file:"Файл DWG / PDF / ZIP",upload:"ЗАГРУЗИТЬ ПРОЕКТ",addAdmin:"ДОБАВИТЬ АДМИНА",loading:"Загрузка...",search:"Поиск...",empty:"Проектов пока нет.",download:"СКАЧАТЬ",sent:"Ваш запрос отправлен!",error:"Произошла ошибка.",noAuth:"Откройте Mini App через Telegram.",statsOrders:"ЗАКАЗЫ",statsProjects:"ПРОЕКТЫ",statsUsers:"ПОЛЬЗОВАТЕЛИ",statsAdmins:"АДМИНЫ",statusNew:"Новый",statusTaken:"Принят",statusProgress:"В работе",statusDone:"Завершён",take:"Принять",delete:"Удалить",added:"Администратор добавлен",adminId:"Telegram ID",noAdmins:"Администраторы не найдены.",completedPortfolio:"Завершённые проекты",portfolioHint:"Укажите номер образца в заказе",referenceNumber:"Номер образца (необязательно)",previewImage:"Изображение проекта (JPG, PNG, WEBP)",markCompleted:"Добавить в альбом завершённых проектов",sample:"ОБРАЗЕЦ"},
 en:{navigation:"NAVIGATION",home:"Home",catalog:"Project catalog",newOrder:"Place an order",management:"MANAGEMENT",dashboard:"Admin dashboard",manageProjects:"Manage projects",manageOrders:"Orders",admins:"Administrators",secure:"Secure connection",premium:"PREMIUM PROJECT STUDIO",heroTitle:'We turn <em>ideas into projects.</em>',heroText:"Architecture, drafting, interior design and 3D visualization.",startOrder:"NEW ORDER ↗",services:"SERVICES",directions:"Services",sixCategories:"6 main categories",phone:"Your phone number",service:"Service type",budget:"Estimated budget",description:"Project description",sendRequest:"SEND REQUEST ↗",projectTitle:"Project title",category:"Category",file:"DWG / PDF / ZIP file",upload:"UPLOAD PROJECT",addAdmin:"ADD ADMIN",loading:"Loading...",search:"Search...",empty:"No projects yet.",download:"DOWNLOAD",sent:"Your request has been sent!",error:"An error occurred.",noAuth:"Open the Mini App inside Telegram.",statsOrders:"ORDERS",statsProjects:"PROJECTS",statsUsers:"USERS",statsAdmins:"ADMINS",statusNew:"New",statusTaken:"Accepted",statusProgress:"In progress",statusDone:"Completed",take:"Accept",delete:"Delete",added:"Administrator added",adminId:"Telegram ID",noAdmins:"No administrators found.",completedPortfolio:"Completed projects",portfolioHint:"Include the sample number in your order",referenceNumber:"Sample number (optional)",previewImage:"Project preview image (JPG, PNG, WEBP)",markCompleted:"Add to completed projects album",sample:"SAMPLE"}
};
let lang=localStorage.getItem("ap_lang")||"uz", isAdmin=false, isSuper=false, projects=[];
let portfolioGalleryItems=[], catalogGalleryItems=[], galleryItems=[], galleryIndex=0;
const tr=k=>dict[lang][k]||dict.uz[k]||k;
function toast(t){const e=$("#toast");e.textContent=t;e.classList.add("show");setTimeout(()=>e.classList.remove("show"),2600)}
async function api(url,opts={}){const h=new Headers(opts.headers||{});h.set("X-Telegram-Init-Data",initData);if(opts.body&&!(opts.body instanceof FormData))h.set("Content-Type","application/json");const r=await fetch(url,{...opts,headers:h});let d={};try{d=await r.json()}catch{}if(!r.ok)throw Error(d.error||`HTTP ${r.status}`);return d}
function applyLanguage(){document.documentElement.lang=lang;$("#language").value=lang;$$("[data-i18n]").forEach(e=>{const k=e.dataset.i18n;if(dict[lang][k])e.innerHTML=dict[lang][k]});$("#searchProjects").placeholder=tr("search");renderCategories();renderServiceSelect();renderProjects()}
function renderCategories(){
 const g=$("#categoryGrid");
 g.innerHTML=categories.map((c,i)=>`<article class="category" data-cat="${c.id}" role="button" tabindex="0" aria-label="${c[lang]}"><div class="num">0${i+1}</div><div class="ico">${c.icon}</div><h3>${c[lang]}</h3><p>${categoryDescription(c.id)}</p><span class="category-link">${lang==="uz"?"Ko‘rish →":lang==="ru"?"Смотреть →":"Explore →"}</span></article>`).join("");
 $("#categoryFilters").innerHTML=`<button class="active" data-filter="all">${lang==="uz"?"BARCHASI":lang==="ru"?"ВСЕ":"ALL"}</button>`+categories.map(c=>`<button data-filter="${c.id}">${c[lang]}</button>`).join("");
 $$("[data-filter]").forEach(b=>b.onclick=()=>setCatalogFilter(b.dataset.filter));
 $$("[data-cat]").forEach(card=>{
   const open=()=>setCatalogFilter(card.dataset.cat);
   card.onclick=open;
   card.onkeydown=e=>{if(e.key==="Enter"||e.key===" "){e.preventDefault();open()}};
 });
}
function categoryDescription(id){
 const descriptions={
  building:{uz:"Uy, ofis, maktab va boshqa binolar",ru:"Дома, офисы, школы и другие здания",en:"Homes, offices, schools and other buildings"},
  interior:{uz:"Interyer dizayn va mebel chizmalari",ru:"Дизайн интерьера и чертежи мебели",en:"Interior design and furniture drawings"},
  infra:{uz:"Yo‘l, ko‘prik va elektr chizmalari",ru:"Дороги, мосты и электрические схемы",en:"Roads, bridges and electrical drawings"},
  structure:{uz:"Fundament va konstruktiv yechimlar",ru:"Фундаменты и конструктивные решения",en:"Foundations and structural solutions"},
  landscape:{uz:"Landshaft va maxsus loyihalar",ru:"Ландшафтные и специальные проекты",en:"Landscape and special projects"},
  materials:{uz:"Shablonlar, hatch va teksturalar",ru:"Шаблоны, штриховки и текстуры",en:"Templates, hatches and textures"}
 };
 return descriptions[id][lang];
}
function setCatalogFilter(filter){
 activeFilter=filter;
 page("catalog");
}
function renderServiceSelect(){
 const groupOpts=categories.map(c=>`<option value="${c[lang]}">${c[lang]}</option>`).join("");
 $("#serviceSelect").innerHTML=groupOpts;
 $("#adminCategory").innerHTML=subcategoryLabels.uz.map((canonical,i)=>`<option value="${canonical}">${subcategoryLabels[lang][i]}</option>`).join("");
}
let activeFilter="all";
function renderProjects(filter=activeFilter){
 activeFilter=filter;
 const q=($("#searchProjects")?.value||"").toLowerCase();
 const selectedGroup=categories.find(c=>c.id===filter);
 const allowed=selectedGroup?selectedGroup.values:null;
 const norm = value => String(value ?? "").normalize("NFC").trim();
 const list=projects.filter(p=>(filter==="all"|| (allowed&&allowed.some(v=>norm(v)===norm(p.category))) || (!selectedGroup&&norm(p.category)===norm(filter)))&&(`${p.title} ${p.category} ${p.description||""}`).toLowerCase().includes(q));
 catalogGalleryItems=list.filter(p=>p.preview_image_url);
 const galleryIndexById=new Map(catalogGalleryItems.map((p,i)=>[String(p.id),i]));
 $("#projectGrid").innerHTML=list.length?list.map(p=>`<article class="project-card">${p.preview_image_url?`<img class="project-preview" data-gallery="catalog" data-index="${galleryIndexById.get(String(p.id))}" src="${esc(p.preview_image_url)}" alt="${esc(p.title)}" loading="lazy">`:``}<h3>${esc(p.title)}</h3><div class="meta">${esc(p.category||"")} · ${esc(p.file_format||"FILE").toUpperCase()}</div><p>${esc(p.description||"")}</p><a href="/api/projects/${p.id}/download" target="_blank" rel="noopener">${tr("download")} ↗</a></article>`).join(""):`<div class="empty">${tr("empty")}</div>`;
 $$("#categoryFilters button").forEach(b=>b.classList.toggle("active",b.dataset.filter===filter));
}
function esc(s){return String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]))}
async function loadCatalog(filter=activeFilter){try{projects=(await api("/api/projects")).items||[];renderProjects(filter);}catch(e){$("#projectGrid").innerHTML=`<div class="empty">${esc(e.message)}</div>`}}
async function loadPortfolio(){const grid=$("#portfolioGrid");if(!grid)return;try{const d=await api("/api/portfolio");const items=d.items||[];portfolioGalleryItems=items.filter(p=>p.preview_image_url);const indexById=new Map(portfolioGalleryItems.map((p,i)=>[String(p.id),i]));grid.innerHTML=items.length?items.map(p=>`<article class="portfolio-card"><img data-gallery="portfolio" data-index="${indexById.get(String(p.id))??0}" src="${esc(p.preview_image_url)}" alt="${esc(p.title)}" loading="lazy"><div class="portfolio-overlay"><b>#${String(p.id).padStart(3,"0")}</b><span>${esc(p.title)}</span><small>${esc(p.category||"")}</small></div></article>`).join(""):`<div class="empty">${lang==="uz"?"Hozircha yakunlangan ishlar yo‘q.":lang==="ru"?"Пока нет завершённых работ.":"No completed projects yet."}</div>`}catch(e){grid.innerHTML=`<div class="empty">${esc(e.message)}</div>`}}
function showGallery(items,index){if(!items?.length)return;galleryItems=items;galleryIndex=Math.max(0,Math.min(index,items.length-1));const modal=$("#galleryModal");modal.classList.add("open");modal.setAttribute("aria-hidden","false");document.body.style.overflow="hidden";updateGallery();}
function updateGallery(){const item=galleryItems[galleryIndex];if(!item)return;$("#galleryImage").src=item.preview_image_url;$("#galleryImage").alt=item.title||"Loyiha rasmi";$("#galleryCaption").textContent=item.title||"AUTOCAD PROJECTS";$("#galleryCount").textContent=`${galleryIndex+1} / ${galleryItems.length}`;$(".gallery-prev").disabled=galleryIndex===0;$(".gallery-next").disabled=galleryIndex===galleryItems.length-1;}
function closeGallery(){const modal=$("#galleryModal");modal.classList.remove("open");modal.setAttribute("aria-hidden","true");$("#galleryImage").removeAttribute("src");document.body.style.overflow="";}
function moveGallery(step){const next=galleryIndex+step;if(next>=0&&next<galleryItems.length){galleryIndex=next;updateGallery();}}
function page(id){$$(".page").forEach(p=>p.classList.toggle("show",p.id===id));$$(".nav").forEach(n=>n.classList.toggle("active",n.dataset.page===id));const active=$(`[data-page="${id}"] b`);$("#pageTitle").textContent=active?.textContent||({home:tr("home"),catalog:tr("catalog"),orders:tr("newOrder")}[id]||"AUTOCAD PROJECTS");if(id==="catalog")loadCatalog(activeFilter);if(id==="home")loadPortfolio();if(id==="dashboard")loadStats();if(id==="projects")loadAdminProjects();if(id==="manageOrders")loadOrders();if(id==="admins")loadAdmins()}
$$(".nav").forEach(n=>n.onclick=()=>page(n.dataset.page));$$("[data-go]").forEach(b=>b.onclick=()=>page(b.dataset.go));
$("#language").onchange=e=>{lang=e.target.value;localStorage.setItem("ap_lang",lang);applyLanguage();page("home")};
// Telegram Mini App fullscreen: use Telegram's API (not the browser Fullscreen API).
// Older Telegram clients can only expand the Mini App to its maximum available height.
const fullscreenButton = $("#fullscreen");
function updateFullscreenButton(){
  const active = !!tg?.isFullscreen;
  fullscreenButton?.classList.toggle("is-fullscreen", active);
  fullscreenButton?.setAttribute("aria-label", active ? "Exit fullscreen" : "Enter fullscreen");
  fullscreenButton?.setAttribute("title", active ? "Exit fullscreen" : "Enter fullscreen");
}
fullscreenButton?.addEventListener("click", async (event)=>{
  event.preventDefault();
  try {
    if (tg && typeof tg.requestFullscreen === "function" &&
        (typeof tg.isVersionAtLeast !== "function" || tg.isVersionAtLeast("8.0"))) {
      if (tg.isFullscreen && typeof tg.exitFullscreen === "function") {
        await tg.exitFullscreen();
      } else {
        await tg.requestFullscreen();
      }
      updateFullscreenButton();
      return;
    }
    // Telegram clients without fullscreen API support: expand as far as allowed.
    if (tg && typeof tg.expand === "function") {
      tg.expand();
      toast("Telegram versiyangiz to‘liq ekran rejimini qo‘llamaydi. Mini App maksimal balandlikka kengaytirildi.");
      return;
    }
    // Browser preview fallback only; Telegram normally uses the API above.
    if (document.fullscreenElement) await document.exitFullscreen();
    else if (document.documentElement.requestFullscreen) await document.documentElement.requestFullscreen();
    else toast("To‘liq ekran rejimi bu oynada qo‘llab-quvvatlanmaydi.");
  } catch (error) {
    if (tg && typeof tg.expand === "function") tg.expand();
    toast("Telegram to‘liq ekran rejimini rad etdi. Telegram ilovasini yangilang.");
  }
  updateFullscreenButton();
});
tg?.onEvent?.("fullscreenChanged", ()=>{ updateFullscreenButton(); syncTelegramViewport(); });
tg?.onEvent?.("fullscreenFailed", ()=>{
  tg?.expand?.();
  updateFullscreenButton();
  toast("To‘liq ekran rejimi qurilmangizda qo‘llab-quvvatlanmaydi.");
});
updateFullscreenButton();
$("#searchProjects").oninput=()=>renderProjects(activeFilter);
// Gallery controls: open images as a navigable album, with keyboard support.
document.addEventListener("click",event=>{
 const trigger=event.target.closest("[data-gallery]");
 if(trigger){const source=trigger.dataset.gallery==="portfolio"?portfolioGalleryItems:catalogGalleryItems;showGallery(source,Number(trigger.dataset.index)||0);return;}
 if(event.target.closest(".gallery-close")){closeGallery();return;}
 if(event.target.closest(".gallery-prev")){moveGallery(-1);return;}
 if(event.target.closest(".gallery-next")){moveGallery(1);return;}
 if(event.target.id==="galleryModal")closeGallery();
});
document.addEventListener("keydown",event=>{if(!$("#galleryModal")?.classList.contains("open"))return;if(event.key==="Escape")closeGallery();if(event.key==="ArrowLeft")moveGallery(-1);if(event.key==="ArrowRight")moveGallery(1);});

$("#orderForm").onsubmit=async e=>{e.preventDefault();const f=new FormData(e.target);const payload=Object.fromEntries(f.entries());try{await api("/api/orders",{method:"POST",body:JSON.stringify(payload)});$("#orderNote").textContent=tr("sent");e.target.reset();toast(tr("sent"))}catch(err){$("#orderNote").textContent=err.message;toast(err.message)}};
async function checkAdmin(){try{const d=await api("/api/admin/me");isAdmin=true;isSuper=!!d.super_admin;$("#adminNav").hidden=false;$("#adminsNav").hidden=!isSuper;const u=tg?.initDataUnsafe?.user;$("#userChip").textContent=(u?.first_name||"A").slice(0,2).toUpperCase()}catch{isAdmin=false;$("#adminNav").hidden=true;$("#userChip").textContent="AP"}}
async function loadStats(){try{const [p,o,a]=await Promise.all([api("/api/admin/projects"),api("/api/admin/orders"),isSuper?api("/api/admin/admins"):{items:[]}]);$("#stats").innerHTML=[[tr("statsOrders"),o.items?.length||0],[tr("statsProjects"),p.items?.length||0],[tr("statsUsers"),"—"],[tr("statsAdmins"),(a.items?.length||0)+(isSuper?1:0)]].map(x=>`<div class="stat"><small>${x[0]}</small><strong>${x[1]}</strong></div>`).join("")}catch(e){toast(e.message)}}
async function loadAdminProjects(){try{const d=await api("/api/admin/projects");$("#adminProjectList").innerHTML=(d.items||[]).map(p=>`<div class="stack-card"><div><b>${esc(p.title)}</b><small>#${String(p.id).padStart(3,"0")} · ${esc(p.category)} · ${p.is_completed?"Yakunlangan":"Jarayonda"}</small></div><button class="danger" data-del-project="${p.id}">${tr("delete")}</button></div>`).join("")||`<div class="empty">${tr("empty")}</div>`;$$("[data-del-project]").forEach(b=>b.onclick=async()=>{if(!confirm(tr("delete")+"?"))return;try{await api("/api/admin/projects",{method:"DELETE",body:JSON.stringify({id:+b.dataset.delProject})});loadAdminProjects();loadCatalog()}catch(e){toast(e.message)}})}catch(e){toast(e.message)}}
$("#projectForm").onsubmit=async e=>{e.preventDefault();try{const fd=new FormData(e.target);await api("/api/admin/projects",{method:"POST",body:fd});$("#projectNote").textContent="OK";e.target.reset();loadAdminProjects();toast("Uploaded")}catch(err){$("#projectNote").textContent=err.message;toast(err.message)}};
async function loadOrders(){try{const d=await api("/api/admin/orders");$("#ordersList").innerHTML=(d.items||[]).map(o=>`<div class="stack-card"><div><b>#${o.id} · ${esc(o.service_type||"")}</b><small>${esc(o.request_text||"")} · ${esc(o.phone||"")} · ${esc(o.status||"new")}</small></div><select data-order-status="${o.id}"><option value="new">new</option><option value="taken">taken</option><option value="in_progress">in_progress</option><option value="completed">completed</option><option value="cancelled">cancelled</option></select></div>`).join("")||`<div class="empty">${tr("empty")}</div>`;$$("[data-order-status]").forEach(sel=>{sel.value=(d.items.find(o=>String(o.id)===sel.dataset.orderStatus)||{}).status||"new";sel.onchange=async()=>{try{await api("/api/admin/orders",{method:"PATCH",body:JSON.stringify({id:+sel.dataset.orderStatus,status:sel.value})});toast("Updated")}catch(e){toast(e.message);loadOrders()}}})}catch(e){toast(e.message)}}
async function loadAdmins(){if(!isSuper)return;try{const d=await api("/api/admin/admins");$("#adminsList").innerHTML=(d.items||[]).map(a=>`<div class="stack-card"><div><b>${esc(a.username||("Telegram ID: "+a.telegram_id))}</b><small>${tr("adminId")}: ${a.telegram_id} · ${esc(a.created_at||"")}</small></div><button class="danger" data-remove-admin="${a.telegram_id}">${tr("delete")}</button></div>`).join("")||`<div class="empty">${tr("noAdmins")}</div>`;$$("[data-remove-admin]").forEach(b=>b.onclick=async()=>{try{await api("/api/admin/admins",{method:"DELETE",body:JSON.stringify({telegram_id:+b.dataset.removeAdmin})});loadAdmins()}catch(e){toast(e.message)}})}catch(e){toast(e.message)}}
$("#adminForm").onsubmit=async e=>{e.preventDefault();try{const id=+new FormData(e.target).get("telegram_id");await api("/api/admin/admins",{method:"POST",body:JSON.stringify({telegram_id:id})});e.target.reset();loadAdmins();toast(tr("added"))}catch(err){toast(err.message)}};
(async()=>{applyLanguage();await checkAdmin();if(!initData){toast(tr("noAuth"))}await loadCatalog();await loadPortfolio();})();
