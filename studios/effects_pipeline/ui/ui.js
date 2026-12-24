import { api, size } from './api.js';
import { state } from './state.js';
function $(id){return document.getElementById(id);}
function esc(value){return String(value??'').replace(/[&<>"']/g,char=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[char]));}
function msg(message,bad=false){
 const toast=$('toast');if(!toast)return;
 toast.textContent=String(message??'');toast.style.borderColor=bad?'#a94d5c':'#53749a';
 toast.classList.add('show');clearTimeout(msg.timer);msg.timer=setTimeout(()=>toast.classList.remove('show'),3600);
}
function renderProjects(){
 const host=$('projects');if(!host)return;
 if(!state.projects.length){host.innerHTML='<div class="empty-list">No projects yet. Create your first event.</div>';return;}
 host.innerHTML=state.projects.map(p=>'<button class="project '+(state.project?.id===p.id?'active':'')+'" data-project="'+esc(p.id)+'"><strong>'+esc(p.name)+'</strong><small>'+esc(p.engine)+' · '+Number(p.layerCount||0)+' layers · '+size(p.storageBytes||0)+'</small></button>').join('');
}
async function openProject(id){
 const project=await api('/projects/'+encodeURIComponent(id));
 state.project=project;state.layer=null;state.result=null;
 localStorage.setItem('sculta-effects-project',id);
 try{state.result=await api('/projects/'+encodeURIComponent(id)+'/result');}catch(error){state.result=null;}
 $('projectTitle').textContent=project.name;
 $('projectSubtitle').textContent='Updated '+new Date(project.updatedAt||Date.now()).toLocaleString();
 $('engineBadge').textContent=project.engine.toUpperCase();
 $('qualityBadge').textContent=project.qualityProfile.toUpperCase();
 $('storage').textContent=size(project.storage?.usedBytes||0)+' / '+size(project.storage?.maxBytes||0);
 $('renderBtn').disabled=false;$('exportBtn').disabled=false;
 $('renderMessage').textContent=project.render?.status||'Not rendered';
 $('renderState').textContent=project.render?.status||'Not rendered';
 const {renderTimeline,renderResults}=await import('./main.js').catch(()=>({}));
 if(typeof renderTimeline==='function')renderTimeline();
 if(typeof renderResults==='function')renderResults();
 renderProjects();
}
function renderProject(){if(!state.project)return;renderProjects();}
export {$,esc,msg,openProject,renderProject,renderProjects};
