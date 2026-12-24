import { api, fileUrl, size, TOKEN } from './api.js';
import { state } from './state.js';
import { $, msg, esc, openProject, renderProject, renderProjects } from './ui.js';

const byId = id => $(id);
const safe = (value, fallback='') => value == null ? fallback : String(value);
let toastTimer = 0;

async function refreshProjects() {
  const data = await api('/projects');
  state.projects = Array.isArray(data.projects) ? data.projects : [];
  renderProjects();
}
function setStatus(text, online=false) {
  byId('serverStatus').textContent = text;
  byId('statusDot').classList.toggle('online', online);
}
function fillSelect(select, entries, placeholder) {
  select.replaceChildren();
  const first = document.createElement('option'); first.value=''; first.textContent=placeholder; select.append(first);
  entries.forEach(item => { const option=document.createElement('option'); option.value=item.id; option.textContent=item.id.replace(/-/g,' '); select.append(option); });
}
async function boot() {
  const query = new URLSearchParams(location.search);
  const incomingToken = query.get('token');
  if (incomingToken) {
    localStorage.setItem('scultaEffectsToken', incomingToken);
    history.replaceState(null, '', location.pathname);
    location.reload();
    return;
  }
  try {
    const catalog = await api('/catalog');
    state.catalog = catalog;
    fillSelect(byId('template'), catalog.templates || [], 'Choose a template');
    byId('templateCount').textContent = String((catalog.templates || []).length);
    state.presets = {vfx:catalog.vfx || [], sfx:catalog.sfx || []};
    await refreshProjects();
    setStatus('Local pipeline connected', true);
    const remembered=localStorage.getItem('sculta-effects-project');
    const project=state.projects.find(p=>p.id===remembered) || state.projects[0];
    if(project) await openProject(project.id);
  } catch(error) {
    setStatus('Pipeline unavailable', false);
    msg(error.message || 'Could not connect to the local pipeline.', true);
  }
}
function renderProjects() {
  const host=byId('projects');
  if(!state.projects.length){host.innerHTML='<div class="empty-list">No projects yet. Create your first event.</div>';return;}
  host.innerHTML=state.projects.map(p=>'<button class="project '+(state.project?.id===p.id?'active':'')+'" data-project="'+esc(p.id)+'"><strong>'+esc(p.name)+'</strong><small>'+esc(p.engine)+' · '+Number(p.layerCount||0)+' layers · '+size(p.storageBytes||0)+'</small></button>').join('');
  host.querySelectorAll('[data-project]').forEach(button=>button.addEventListener('click',()=>openProject(button.dataset.project).catch(e=>msg(e.message,true))));
}
function renderTimeline() {
  const project=state.project, host=byId('tracks');
  if(!project){host.innerHTML='<div class="empty-list">Create a project to begin.</div>';return;}
  const duration=Math.max(.1,Number(project.timeline?.durationSeconds)||.1);
  byId('timelineDuration').textContent=duration.toFixed(1)+'s';
  byId('layerCount').textContent=String(project.layers.length);
  if(!project.layers.length){host.innerHTML='<div class="empty-list">No layers yet. Add a VFX or SFX layer above.</div>';return;}
  host.innerHTML=project.layers.map(layer=>{
    const left=Math.max(0,Math.min(100,Number(layer.startSeconds)/duration*100));
    const width=Math.max(1,Math.min(100-left,Number(layer.durationSeconds)/duration*100));
    return '<div class="track"><div class="track-label"><small>'+esc(layer.kind.toUpperCase())+'</small>'+esc(layer.name)+'</div><div class="lane"><button class="clip '+(layer.kind==='sfx'?'sfx ':'')+(state.layer===layer.id?'selected':'')+'" data-layer="'+esc(layer.id)+'" style="left:'+left+'%;width:'+width+'%">'+esc(layer.name)+'</button></div></div>';
  }).join('');
  host.querySelectorAll('[data-layer]').forEach(button=>button.addEventListener('click',()=>selectLayer(button.dataset.layer)));
}
function selectLayer(id) {
  const layer=state.project?.layers.find(item=>item.id===id);
  if(!layer)return;
  state.layer=id;
  byId('noLayer').classList.add('hidden');byId('editor').classList.remove('hidden');
  byId('layerName').value=layer.name;byId('layerKind').value=layer.kind;
  const presets=state.presets[layer.kind]||[];
  fillSelect(byId('layerPreset'),presets,'Choose preset');
  byId('layerPreset').value=layer.source?.preset||presets[0]?.id||'';
  byId('layerStart').value=layer.startSeconds;byId('layerDuration').value=layer.durationSeconds;
  byId('layerSeed').value=layer.params?.seed??7;byId('layerVolume').value=layer.params?.volume??.85;
  byId('layerVolume').disabled=layer.kind!=='sfx';
  renderTimeline();
}
function clearSelection(){state.layer=null;byId('editor').classList.add('hidden');byId('noLayer').classList.remove('hidden');renderTimeline();}
async function addLayer(kind) {
  if(!state.project){msg('Create or open a project first.',true);return;}
  const presets=state.presets[kind]||[];
  if(!presets.length){msg('No '+kind.toUpperCase()+' presets are available in the catalog.',true);return;}
  const preset=presets[0].id;
  const profile=state.catalog.profiles[state.project.qualityProfile];
  const params=kind==='vfx'?{frames:profile.frames,resolution:profile.resolution,columns:profile.columns,fps:profile.fps,seed:7,tint:[255,255,255],engine:state.project.engine}:{sample_rate:profile.sample_rate,seed:7,volume:.85,pitch:1,engine:state.project.engine};
  const duration=kind==='vfx'?Math.max(.1,profile.frames/profile.fps):Math.max(.1,Number(byId('layerDuration').value)||1);
  try{
    const layer=await api('/projects/'+state.project.id+'/layers',{method:'POST',body:JSON.stringify({kind,preset,name:preset+'-'+kind,startSeconds:0,durationSeconds:duration,params})});
    await openProject(state.project.id);selectLayer(layer.id);msg(kind.toUpperCase()+' layer added.');
  }catch(error){msg(error.message,true);}
}
async function saveLayer() {
  const p=state.project,layer=p?.layers.find(item=>item.id===state.layer);if(!layer)return;
  const kind=byId('layerKind').value;
  if(kind!==layer.kind){msg('Layer type cannot be changed after creation. Add a new layer of the other type.',true);return;}
  const params={...layer.params,seed:Number(byId('layerSeed').value)};
  if(kind==='sfx')params.volume=Number(byId('layerVolume').value);
  const source={...layer.source,preset:byId('layerPreset').value};
  try{
    await api('/projects/'+p.id+'/layers/'+layer.id,{method:'PATCH',body:JSON.stringify({name:byId('layerName').value,startSeconds:Number(byId('layerStart').value),durationSeconds:Number(byId('layerDuration').value),params,source})});
    await openProject(p.id);selectLayer(layer.id);msg('Layer saved. Render again to refresh generated assets.');
  }catch(error){msg(error.message,true);}
}
async function deleteLayer() {
  const p=state.project,id=state.layer;if(!p||!id)return;
  if(!confirm('Remove this layer from the project?'))return;
  try{await api('/projects/'+p.id+'/layers/'+id,{method:'DELETE'});await openProject(p.id);clearSelection();msg('Layer removed.');}
  catch(error){msg(error.message,true);}
}
async function createProject(template=null) {
  const name=prompt('Name this project','New Game Event');if(!name?.trim())return;
  try{
    const p=await api('/projects',{method:'POST',body:JSON.stringify({name:name.trim(),engine:'roblox',qualityProfile:'game',durationSeconds:5,fps:24,template:template||null})});
    await refreshProjects();await openProject(p.id);msg('Project created.');
  }catch(error){msg(error.message,true);}
}
async function render() {
  const p=state.project;if(!p)return;
  byId('renderBtn').disabled=true;byId('renderMessage').textContent='Render queued…';byId('renderBar').style.width='0%';
  try{
    const job=await api('/projects/'+p.id+'/render',{method:'POST',body:'{}'});
    await poll(job.id);
  }catch(error){msg(error.message,true);byId('renderBtn').disabled=false;}
}
async function poll(jobId) {
  const deadline=Date.now()+10*60*1000;
  while(Date.now()<deadline){
    const job=await api('/jobs/'+jobId);
    byId('renderBar').style.width=Math.round(Math.max(0,Math.min(1,Number(job.progress)||0))*100)+'%';
    byId('renderMessage').textContent=job.status==='running'?'Rendering '+(job.completed||0)+' / '+(job.total||0)+'…':job.status;
    if(job.status==='completed'){byId('renderBtn').disabled=false;await openProject(state.project.id);msg('Render completed. Review the output before delivery.');return;}
    if(job.status==='failed'){throw new Error(job.error||'Render failed');}
    await new Promise(resolve=>setTimeout(resolve,700));
  }
  throw new Error('Render is taking longer than expected. Check the project again in a moment.');
}
async function exportProject() {
  if(!state.project)return;
  try{
    const result=await api('/projects/'+state.project.id+'/export',{method:'POST',body:'{}'});
    const link=document.createElement('a');link.href=fileUrl(result.url);link.download='';document.body.append(link);link.click();link.remove();
    msg('Project ZIP ready · '+size(result.bytes)+' · '+result.filesIncluded+' files.');
  }catch(error){msg(error.message,true);}
}
function renderResults() {
  const host=byId('assets'),result=state.result;
  if(!result){byId('resultBadge').textContent='Not rendered';host.innerHTML='<div class="empty-list">Rendered media will appear here after the first render.</div>';byId('renderState').textContent='Not rendered';byId('previewEmpty').classList.remove('hidden');byId('previewImage').classList.add('hidden');return;}
  byId('resultBadge').textContent='Render available';byId('renderState').textContent=state.project.render?.status||'Ready';
  const rows=[];
  for(const group of ['vfx','sfx'])for(const layer of result[group]||[])for(const asset of layer.assets||[]){
    const url=fileUrl(asset.url);const name=asset.path.split('/').pop();
    rows.push('<div class="result-row"><span class="pill">'+group.toUpperCase()+'</span><strong>'+esc(layer.name)+'</strong><span class="muted small">'+esc(name)+' · '+size(asset.bytes)+'</span><span class="grow"></span>'+(/\.(wav|wave|mp3|ogg|flac|aiff?|m4a)$/i.test(name)?'<audio controls preload="none" src="'+url+'"></audio>':'<a href="'+url+'" target="_blank" rel="noopener">Open asset ↗</a>')+'</div>');
  }
  host.innerHTML=rows.join('')||'<div class="empty-list">Render completed, but no output assets were listed.</div>';
  const visual=(result.vfx||[]).flatMap(layer=>layer.assets||[]).find(asset=>/\.png$/i.test(asset.path)&&/preview/i.test(asset.path));
  if(visual){byId('previewImage').src=fileUrl(visual.url);byId('previewImage').classList.remove('hidden');byId('previewEmpty').classList.add('hidden');}
  else{byId('previewImage').classList.add('hidden');byId('previewEmpty').classList.remove('hidden');}
}
function bind() {
  byId('newBtn').addEventListener('click',()=>createProject());
  byId('createTemplateBtn').addEventListener('click',()=>{const id=byId('template').value;if(!id){msg('Choose a template first.',true);return;}createProject(id);});
  byId('addVfxBtn').addEventListener('click',()=>addLayer('vfx'));
  byId('addSfxBtn').addEventListener('click',()=>addLayer('sfx'));
  byId('saveLayerBtn').addEventListener('click',saveLayer);
  byId('deleteLayerBtn').addEventListener('click',deleteLayer);
  byId('renderBtn').addEventListener('click',render);
  byId('exportBtn').addEventListener('click',exportProject);
  byId('layerKind').addEventListener('change',()=>{if(state.layer)selectLayer(state.layer);});
  byId('browseBtn').addEventListener('click',()=>byId('importFile').click());
  byId('importFile').addEventListener('change',event=>uploadFiles(event.target.files));
}
async function uploadFiles(files) {
  if(!state.project||!files?.length){msg('Open a project and choose files first.',true);return;}
  const projectId=state.project.id,kind=byId('importKind').value;
  for(const file of Array.from(files)){
    try{
      const response=await fetch('/api/projects/'+projectId+'/assets?kind='+encodeURIComponent(kind)+'&name='+encodeURIComponent(file.name),{method:'POST',headers:{'Content-Type':'application/octet-stream',...(TOKEN?{Authorization:'Bearer '+TOKEN}:{})},body:file});
      const body=await response.json();if(!response.ok)throw new Error(body.error||'Upload failed');
    }catch(error){msg(file.name+': '+error.message,true);return;}
  }
  await openProject(projectId);msg('Imported '+files.length+' source file(s). Original files are preserved.');
}
document.addEventListener('studios:project-opened',()=>{renderTimeline();renderResults();});
document.addEventListener('DOMContentLoaded',()=>{bind();boot();});
export { renderTimeline, renderResults, selectLayer };
