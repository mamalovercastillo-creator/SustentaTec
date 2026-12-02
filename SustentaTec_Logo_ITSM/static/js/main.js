const menuToggle=document.getElementById("menuToggle"),mainNav=document.getElementById("mainNav");
menuToggle.addEventListener("click",()=>{const open=mainNav.classList.toggle("open");menuToggle.setAttribute("aria-expanded",String(open));menuToggle.textContent=open?"×":"☰";});
mainNav.querySelectorAll("a").forEach(a=>a.addEventListener("click",()=>{mainNav.classList.remove("open");menuToggle.setAttribute("aria-expanded","false");menuToggle.textContent="☰";}));

const plantSearch=document.getElementById("plantSearch"),plantGrid=document.getElementById("plantGrid"),catalogStatus=document.getElementById("catalogStatus");
let searchTimer=null,lastQuery="",allLocal=[];
function escapeHTML(value){return String(value??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));}
function plantCard(p){return `<article class="plant-card"><span class="plant-type">${escapeHTML(p.tipo||p.categoria||"Planta")}</span><h3>${escapeHTML(p.nombre)}</h3><span class="scientific">${escapeHTML(p.cientifico||"")}</span><p>${escapeHTML(p.descripcion||"Consulta una fuente botánica para conocer más sobre esta especie.")}</p><button class="plant-detail" data-plant="${encodeURIComponent(JSON.stringify(p))}">Ver ficha completa ↗</button></article>`;}
function renderPlants(list,message){plantGrid.innerHTML=list.map(plantCard).join("");catalogStatus.textContent=message;if(!list.length)plantGrid.innerHTML='<p class="empty-state">No encontramos coincidencias. Prueba con otro nombre o revisa la escritura.</p>';}
async function searchPlants(q){lastQuery=q;if(!q){renderPlants(allLocal.slice(0,9),"Catálogo inicial: prueba el buscador o explora algunas plantas.");return;}
catalogStatus.textContent="Buscando plantas...";try{const response=await fetch(`/api/plantas?q=${encodeURIComponent(q)}`);if(!response.ok)throw new Error("No se pudo consultar");const data=await response.json();if(lastQuery!==q)return;renderPlants(data.resultados,`${data.resultados.length} resultado(s). ${data.fuente}.`);}catch(e){const matches=allLocal.filter(p=>JSON.stringify(p).toLocaleLowerCase("es").includes(q.toLocaleLowerCase("es")));renderPlants(matches,`${matches.length} resultado(s) del catálogo disponible sin conexión.`);}}
plantSearch.addEventListener("input",()=>{clearTimeout(searchTimer);const q=plantSearch.value.trim();searchTimer=setTimeout(()=>searchPlants(q),350);});
document.getElementById("clearSearch").addEventListener("click",()=>{plantSearch.value="";searchPlants("");plantSearch.focus();});
document.querySelectorAll("[data-query]").forEach(b=>b.addEventListener("click",()=>{plantSearch.value=b.dataset.query;document.getElementById("plantas").scrollIntoView({behavior:"smooth"});searchPlants(b.dataset.query);}));
document.getElementById("showAllPlants").addEventListener("click",()=>{plantSearch.value="";renderPlants(allLocal,"Catálogo local completo.");});
fetch("/api/plantas/todas").then(r=>r.json()).then(data=>{allLocal=data.resultados;renderPlants(allLocal.slice(0,9),"Catálogo inicial: prueba el buscador o explora algunas plantas.");}).catch(()=>{catalogStatus.textContent="No se pudo cargar el catálogo. Recarga la página.";});

const modal=document.getElementById("modal"),modalTitle=document.getElementById("modalTitle"),modalText=document.getElementById("modalText"),modalKicker=document.getElementById("modalKicker");
const modalSource=document.getElementById("modalSource");
function openModal(kicker,title,body){modalSource.hidden=true;modalKicker.textContent=kicker;modalTitle.textContent=title;modalText.textContent=body;modal.classList.add("open");modal.setAttribute("aria-hidden","false");document.body.style.overflow="hidden";}
function closeModal(){modal.classList.remove("open");modal.setAttribute("aria-hidden","true");document.body.style.overflow="";}
document.addEventListener("click",e=>{
 const plant=e.target.closest(".plant-detail");if(plant){try{const p=JSON.parse(decodeURIComponent(plant.dataset.plant));openModal(p.tipo||p.categoria||"Ficha de planta",p.nombre,`Nombre científico: ${p.cientifico||"No disponible"}\n\nDescripción: ${p.descripcion||"Sin descripción"}\n\nOrigen o distribución: ${p.origen||"Consultar fuente especializada"}\n\nCuidados: ${p.cuidados||"Dependen de la especie"}\n\nUsos: ${p.usos||"No especificados"}\n\nNota: verifica la identificación y distribución local antes de cultivar o consumir cualquier planta.`);}catch(err){openModal("Ficha de planta","Información no disponible","Intenta de nuevo.");}}
 if(e.target.closest("[data-close]"))closeModal();
 const read=e.target.closest(".read-more");if(read){openModal("SUSTENTATEC / "+read.dataset.category,read.dataset.title,read.dataset.detail);modalSource.href=read.dataset.url;modalSource.textContent="Consultar fuente: "+read.dataset.source+" ↗";modalSource.hidden=false;}
});
document.addEventListener("keydown",e=>{if(e.key==="Escape")closeModal();});

let activeCategory="Todos";
document.querySelectorAll(".filter").forEach(btn=>btn.addEventListener("click",()=>{document.querySelector(".filter.active")?.classList.remove("active");btn.classList.add("active");activeCategory=btn.dataset.filter;document.querySelectorAll(".article-card").forEach(card=>card.hidden=activeCategory!=="Todos"&&card.dataset.category!==activeCategory);}));
