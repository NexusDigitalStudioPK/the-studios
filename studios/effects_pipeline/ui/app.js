/* THE STUDIOS — Web UI App */
(function(){
"use strict";

const $ = (id)=>document.getElementById(id);
const TOKEN = localStorage.getItem('scultaEffectsToken')||'';
const API = '/api';
const state = {
  catalog: null,
  projects: [],
  project: null,
  layer: null,
  result: null,
  job: null,
  images: {},
  ws: 'vfx',      // vfx | sfx | three_d
  playing: false,
  time: 0,
  last: 0,
  raf: 0,
  audioEls: {},
  three: null,
  objSel: null
};

// ---------------- API ----------------
function api(path, opts){
  opts = opts || {};
  opts.headers = opts.headers || {};
  if(TOKEN) opts.headers['Authorization'] = 'Bearer ' + TOKEN;
  if(opts.body && typeof opts.body === 'string') opts.headers['Content-Type'] = 'application/json';
  return fetch(API + path, opts).then(function(r){
    return r.text().then(function(t){
      var d = t;
      try { d = JSON.parse(t); } catch(e){}
      if(!r.ok) throw new Error(d.error || ('HTTP ' + r.status));
      return d;
    });
  });
}

function fileUrl(url){
  if(!url) return '#';
  try {
    var u = new URL(url, location.href);
    if((u.hostname==='127.0.0.1'||u.hostname==='localhost'||u.hostname==='::1') && u.port==='8765' && location.port!=='8765'){
      u.host = location.host; u.protocol = location.protocol;
    }
    if(TOKEN) u.searchParams.set('token', TOKEN);
    return u.href;
  } catch(e){ return url; }
}
function size(n){ return n<1024 ? n+' B' : n<1048576 ? (n/1024).toFixed(1)+' KB' : n<1073741824 ? (n/1048576).toFixed(1)+' MB' : (n/1073741824).toFixed(2)+' GB'; }
function esc(s){ return String(s==null?'':s).replace(/[&<>"']/g, function(c){ return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]; }); }
function msg(t, bad){
  var e = $('toast');
  e.textContent = t;
  e.style.borderColor = bad ? '#aa5360' : '#46668e';
  e.classList.remove('hidden');
  clearTimeout(msg.timer);
  msg.timer = setTimeout(function(){ e.classList.add('hidden'); }, 4200);
}

// ---------------- App init ----------------
function init(){
  var qs = new URLSearchParams(location.search);
  if(qs.get('token')){ localStorage.setItem('scultaEffectsToken', TOKEN); history.replaceState(null,'', location.pathname); }
  api('/api/catalog').then(function(c){
    state.catalog = c;
    $('templateCount').textContent = c.templates.length;
    c.templates.forEach(function(t){ var o = document.createElement('option'); o.value = t.id; o.textContent = t.id.replace(/-/g,' '); $('template').append(o); });
    c.vfx.forEach(function(v){ var o = document.createElement('option'); o.value = v.id; o.textContent = v.id; $('vfxPreset').append(o); });
    c.sfx.forEach(function(v){ var o = document.createElement('option'); o.value = v.id; o.textContent = v.id; $('sfxPreset').append(o); });
    $('serverStatus').textContent = 'Local pipeline online';
    return refreshProjects();
  }).then(function(){
    var id = localStorage.getItem('sculta-effects-project');
    if(id && S.projects.some(function(p){ return p.id === id; })) return openProject(id);
    if(S.projects.length) return openProject(S.projects[0].id);
  }).catch(function(e){ $('serverStatus').textContent = 'Offline'; msg(e.message, true); });
}

// ---------------- Project lifecycle ----------------
function refreshProjects(){
  return api('/api/projects').then(function(d){
    state.projects = d.projects;
    renderProjects();
  });
}
function renderProjects(){
  var el = $('projects');
  el.innerHTML = state.projects.length ? state.projects.map(function(p){
    return '<button class="project '+(state.project && state.project.id === p.id ? 'active' : '')+'" data-project="'+p.id+'"><b>'+esc(p.name)+'</b><small>'+esc(p.engine)+' · '+p.layerCount+' layers · '+size(p.storageBytes)+'</small></button>';
  }).join('') : '<div class="muted tiny">No projects yet. Create one to start.</div>';
  document.querySelectorAll('[data-project]').forEach(function(b){
    b.onclick = function(){ openProject(b.getAttribute('data-project')); };
  });
}
function openProject(id){
  return api('/api/projects/' + id).then(function(p){
    state.project = p;
    state.layer = null;
    state.result = null;
    localStorage.setItem('sculta-effects-project', id);
    return api('/api/projects/' + id + '/result').then(function(r){ state.result = r; }).catch(function(){ state.result = null; });
  }).then(function(){ renderProject(); renderProjects(); });
}
function renderProject(){
  var p = state.project;
  if(!p) return;
  $('projectTitle').textContent = p.name;
  $('engineBadge').textContent = p.engine.toUpperCase();
  $('qualityBadge').textContent = p.qualityProfile.toUpperCase();
  $('storage').textContent = size(p.storage.usedBytes) + ' / ' + size(p.storage.maxBytes);
  ['addVfxLayer','addSfxLayer','add3DObj','renderBtn','exportBtn'].forEach(function(id){ $(id).disabled = false; });
  renderTimeline();
  renderLibrary();
  renderResults();
  setTime(0);
  switchWS(state.ws);
}

function createProject(opts){
  return api('/api/projects', { method: 'POST', body: JSON.stringify(opts) }).then(function(p){
    $('modal').classList.add('hidden');
    return refreshProjects().then(function(){ return openProject(p.id); });
  }).then(function(){ msg('Project created'); }).catch(function(e){ msg(e.message, true); });
}

// ---------------- Layer operations ----------------
function addLayer(kind){
  var p = state.project;
  var profile = state.catalog.profiles[p.qualityProfile];
  var preset = kind === 'vfx' ? $('vfxPreset').value : $('sfxPreset').value;
  var params = kind === 'vfx' ?
    { resolution: profile.resolution, frames: profile.frames, columns: profile.columns, fps: profile.fps, seed: Math.floor(Math.random()*100000), tint: [255,255,255], engine: p.engine } :
    { sample_rate: profile.sample_rate, seed: Math.floor(Math.random()*100000), volume: .85, pitch: 1, engine: p.engine };
  api('/api/projects/' + p.id + '/layers', { method: 'POST', body: JSON.stringify({ kind: kind, preset: preset, startSeconds: state.time, params: params }) })
    .then(function(l){ return openProject(p.id).then(function(){ selectLayer(l.id); }); })
    .catch(function(e){ msg(e.message, true); });
}
function selectLayer(id){
  state.layer = id;
  var l = state.project.layers.find(function(x){ return x.id === id; });
  if(!l) return;
  $('noLayer').classList.add('hidden');
  $('editor').classList.remove('hidden');
  $('kindBadge').textContent = l.kind.toUpperCase();
  $('layerName').value = l.name;
  $('layerStart').value = l.startSeconds;
  $('layerDuration').value = l.durationSeconds;

  // Switch editor based on layer kind
  $('vfxEditor').classList.add('hidden');
  $('sfxEditor').classList.add('hidden');
  $('objEditor').classList.add('hidden');

  if(l.source.type === 'imported'){
    $('importedEditor').classList.remove('hidden');
    $('importedSource').textContent = l.source.path || '';
    if(l.kind === 'sfx'){
      $('importedAudioGain').classList.remove('hidden');
      $('importedGain').value = l.params.volume == null ? 1 : l.params.volume;
      $('importedGainValue').textContent = Number($('importedGain').value).toFixed(2) + '×';
    } else {
      $('importedAudioGain').classList.add('hidden');
    }
    $('layerHelp').textContent = 'Human-authored asset: ' + l.source.path + '. The original source is preserved in the project asset library.';
    return;
  }
  $('importedEditor').classList.add('hidden');

  if(l.kind === 'vfx'){
    $('vfxEditor').classList.remove('hidden');
    var p = l.params;
    $('vfxPreset').value = l.source.preset || state.catalog.vfx[0].id;
    $('vfxResolution').value = p.resolution;
    $('vfxFrames').value = p.frames;
    $('vfxFps').value = p.fps;
    $('vfxSeed').value = p.seed;
    $('vfxColumns').value = p.columns;
    var c = p.tint || [255,255,255];
    $('vfxTint').value = '#' + c.map(function(x){ return Number(x).toString(16).padStart(2,'0'); }).join('');
  } else if(l.kind === 'sfx'){
    $('sfxEditor').classList.remove('hidden');
    var q = l.params;
    $('sfxPreset').value = l.source.preset || state.catalog.sfx[0].id;
    $('sfxRate').value = q.sample_rate;
    $('sfxSeed').value = q.seed;
    $('sfxVolume').value = q.volume;
    $('volumeValue').textContent = Number(q.volume).toFixed(2);
    $('sfxPitch').value = q.pitch;
    $('pitchValue').textContent = Number(q.pitch).toFixed(2) + '×';
  } else if(l.kind === 'three_d'){
    $('objEditor').classList.remove('hidden');
    var q = l.params || {};
    $('objName').value = l.name;
    $('objPosX').value = q.posX == null ? 0 : q.posX;
    $('objPosY').value = q.posY == null ? 0 : q.posY;
    $('objPosZ').value = q.posZ == null ? 0 : q.posZ;
    $('objRotX').value = q.rotX == null ? 0 : q.rotX;
    $('objRotY').value = q.rotY == null ? 0 : q.rotY;
    $('objRotZ').value = q.rotZ == null ? 0 : q.rotZ;
    $('objScaleX').value = q.scaleX == null ? 1 : q.scaleX;
    $('objScaleY').value = q.scaleY == null ? 1 : q.scaleY;
    $('objScaleZ').value = q.scaleZ == null ? 1 : q.scaleZ;
  }
  renderTimeline();
}
function saveLayer(){
  var l = state.project.layers.find(function(x){ return x.id === state.layer; });
  if(!l) return;
  var params = Object.assign({}, l.params);
  var source = Object.assign({}, l.source);

  if(source.type === 'imported'){
    if(l.kind === 'sfx') params.volume = Number($('importedGain').value);
  } else if(l.kind === 'vfx'){
    params.resolution = Number($('vfxResolution').value);
    params.frames = Number($('vfxFrames').value);
    params.fps = Number($('vfxFps').value);
    params.seed = Number($('vfxSeed').value);
    params.columns = Number($('vfxColumns').value);
    var c = $('vfxTint').value;
    params.tint = [ parseInt(c.slice(1,3),16), parseInt(c.slice(3,5),16), parseInt(c.slice(5,7),16) ];
    if(source.type === 'preset') source.preset = $('vfxPreset').value;
  } else if(l.kind === 'sfx'){
    params.sample_rate = Number($('sfxRate').value);
    params.seed = Number($('sfxSeed').value);
    params.volume = Number($('sfxVolume').value);
    params.pitch = Number($('sfxPitch').value);
    if(source.type === 'preset') source.preset = $('sfxPreset').value;
  } else if(l.kind === 'three_d'){
    params.posX = Number($('objPosX').value);
    params.posY = Number($('objPosY').value);
    params.posZ = Number($('objPosZ').value);
    params.rotX = Number($('objRotX').value);
    params.rotY = Number($('objRotY').value);
    params.rotZ = Number($('objRotZ').value);
    params.scaleX = Number($('objScaleX').value);
    params.scaleY = Number($('objScaleY').value);
    params.scaleZ = Number($('objScaleZ').value);
  }

  var raw = $('recipe').disabled ? '' : $('recipe').value.trim();
  if(raw){
    source = { type: 'recipe', recipe: JSON.parse(raw) };
  } else if(source.type === 'recipe'){
    source = { type: 'preset', preset: l.kind === 'vfx' ? $('vfxPreset').value : $('sfxPreset').value };
  }

  api('/api/projects/' + state.project.id + '/layers/' + l.id, {
    method: 'PATCH',
    body: JSON.stringify({
      name: $('layerName').value,
      startSeconds: Number($('layerStart').value),
      durationSeconds: Number($('layerDuration').value),
      params: params,
      source: source
    })
  }).then(function(){ return openProject(state.project.id); })
   .then(function(){ selectLayer(l.id); msg('Layer saved. Re-render to rebuild assets.'); })
   .catch(function(e){ msg(e.message, true); });
}
function deleteLayer(){
  var id = state.layer;
  if(!id) return;
  api('/api/projects/' + state.project.id + '/layers/' + id, { method: 'DELETE' })
    .then(function(){ state.layer = null; return openProject(state.project.id); })
    .then(function(){ $('editor').classList.add('hidden'); $('noLayer').classList.remove('hidden'); msg('Layer removed'); })
    .catch(function(e){ msg(e.message, true); });
}

// ---------------- Render ----------------
function renderProject(){
  var p = state.project;
  $('renderBtn').disabled = true;
  $('renderMessage').textContent = 'Render queued…';
  $('renderBar').style.width = '0%';
  api('/api/projects/' + p.id + '/render', { method: 'POST', body: '{}' })
    .then(function(j){ state.job = j.id; pollJob(j.id); })
    .catch(function(e){ $('renderBtn').disabled = false; msg(e.message, true); });
}
function pollJob(id){
  api('/api/jobs/' + id).then(function(j){
    $('renderBar').style.width = (j.progress * 100) + '%';
    var statusText = j.status === 'running' ? 'Rendering ' + j.completed + '/' + j.total + ': ' + (j.currentLayer ? j.currentLayer.name : 'preparing') + '…'
                 : j.status === 'failed' ? 'Failed: ' + j.error
                 : 'Completed ' + j.completed + ' layers.';
    $('renderMessage').textContent = statusText;
    if(j.status === 'completed'){
      state.job = null;
      $('renderBtn').disabled = false;
      openProject(state.project.id).then(function(){ msg('Render completed'); });
    } else if(j.status === 'failed'){
      state.job = null;
      $('renderBtn').disabled = false;
      msg(j.error, true);
    } else {
      setTimeout(function(){ pollJob(id); }, 650);
    }
  }).catch(function(e){ $('renderBtn').disabled = false; msg(e.message, true); });
}

// ---------------- Result rendering ----------------
function renderResults(){
  var el = $('assets');
  if(!state.result){
    $('resultBadge').textContent = 'Not rendered';
    el.innerHTML = '<div class="muted tiny">Press Render to generate VFX flipbooks, SFX masters/stems and a synchronized event mixdown.</div>';
    return;
  }
  var rows = [];
  var vfx = state.result.vfx || [];
  var sfx = state.result.sfx || [];
  var finalAssets = [];
  vfx.concat(sfx).forEach(function(layer){
    (layer.assets || []).forEach(function(asset){
      var name = asset.path.split('/').pop().toLowerCase();
      if(/\.(png|apng|tga|bmp|gif|jpe?g|webp|tiff?|exr|wav|wave|ogg|flac|mp3|aiff?|m4a|mp4|mov|webm|avi|mkv|glb|gltf|fbx|obj|blend|stl|step|stp|3mf|usd|usda|usdc|vdb|rbxm|rbxl)$/.test(name) && !name.startsWith('preview_') && name !== 'preview.png' && !name.endsWith('_preview.png')){
        finalAssets.push(asset);
      }
    });
  });
  if(state.result.mixdown) finalAssets.push(state.result.mixdown);
  var undersized = finalAssets.filter(function(asset){ return Number(asset.bytes || 0) < 50000000; });
  $('resultBadge').textContent = (state.result.assetCount || 0) + ' files · ' + size(state.result.assetBytes || 0) + ' · ' + (undersized.length ? '50 MB gate failed' : '50 MB gate passed');
  $('renderMessage').textContent = undersized.length ? undersized.length + ' final media asset(s) below 50 MB. Do not export; rerender with genuine detail/resolution or audio duration/quality.' : 'Every final generated media asset meets the minimum. Preview files and manifests are excluded.';
  $('approveBtn').disabled = !vfx.length;
  $('approveAudioBtn').disabled = !sfx.length;

  vfx.forEach(function(l){
    var assets = l.assets || [];
    var preview = assets.find(function(a){ return /preview.*\.png$/i.test(a.path); }) || assets.find(function(a){ return /\.png$/i.test(a.path); });
    rows.push('<article class="result-card vfx-card"><div class="result-card-head"><span class="result-kind vfx-kind">VFX</span><b>' + esc(l.name) + '</b><span class="spacer"></span><span class="muted tiny">' + Number(l.durationSeconds || 0).toFixed(2) + 's</span></div>' +
      (preview ? '<a class="visual-preview" href="' + fileUrl(preview.url) + '" target="_blank" title="Open full resolution VFX texture"><img loading="lazy" src="' + fileUrl(preview.url) + '" alt="' + esc(l.name) + ' preview"></a>' : '<div class="visual-preview no-preview">Preview unavailable</div>') +
      '<div class="result-assets">' + assets.map(function(a){ return '<a class="asset-link" href="' + fileUrl(a.url) + '" target="_blank"><span>' + esc(a.path.split('/').pop()) + '</span><b>' + size(a.bytes) + '</b></a>' }).join('') + '</div></article>');
  });
  sfx.forEach(function(l){
    var assets = l.assets || [];
    var audio = assets.find(function(a){ return /\.(wav|wave|mp3|ogg|flac|aiff?|m4a)$/i.test(a.path); });
    rows.push('<article class="result-card sfx-card"><div class="result-card-head"><span class="result-kind sfx-kind">SFX</span><b>' + esc(l.name) + '</b><span class="spacer"></span><span class="muted tiny">' + Number(l.durationSeconds || 0).toFixed(2) + 's</span></div>' +
      (audio ? '<audio class="result-audio" controls preload="none" src="' + fileUrl(audio.url) + '"></audio>' : '<div class="no-preview">No browser-playable audio master found.</div>') +
      '<div class="result-assets">' + assets.map(function(a){ return '<a class="asset-link" href="' + fileUrl(a.url) + '" target="_blank"><span>' + esc(a.path.split('/').pop()) + '</span><b>' + size(a.bytes) + '</b></a>' }).join('') + '</div></article>');
  });
  if(state.result.mixdown) rows.push('<article class="result-card mix-card"><div class="result-card-head"><span class="result-kind mix-kind">EVENT MIX</span><b>Full synchronized mixdown</b><span class="spacer"></span><b>' + size(state.result.mixdown.bytes) + '</b></div><audio class="result-audio" controls preload="none" src="' + fileUrl(state.result.mixdown.url) + '"></audio><a class="asset-link" href="' + fileUrl(state.result.mixdown.url) + '" target="_blank">Download mixdown WAV ↗</a></article>');
  el.innerHTML = rows.join('') || '<div class="muted tiny">Render completed, but no media assets were returned.</div>';
}

function renderLibrary(){
  var rows = (state.project.assets || []).map(function(a){
    var url = '/api/projects/' + state.project.id + '/assets/' + a.path.split('/').map(encodeURIComponent).join('/');
    return '<div class="asset"><span>' + esc(a.name) + '<br><span class="muted">' + a.kind + ' · ' + size(a.bytes) + '</span></span><a href="' + url + '" target="_blank">Open ↗</a></div>';
  });
  $('library').innerHTML = rows.join('') || '<div class="muted tiny">No imported source assets yet.</div>';
}

// ---------------- Timeline / Playback ----------------
function renderTimeline(){
  var p = state.project;
  if(!p) return;
  var d = p.timeline.durationSeconds;
  var rulerHtml = '';
  for(var i = 0; i <= 6; i++) rulerHtml += '<span style="left:' + (i/6*100) + '%;text-align:' + (i===0?'left': i===6?'right':'center') + '">' + (d*i/6).toFixed(1) + 's</span>';
  $('ruler').innerHTML = rulerHtml;

  var tracksHtml = p.layers.length ? p.layers.map(function(l){
    var left = Math.max(0, l.startSeconds / d * 100);
    var w = Math.min(100 - left, l.durationSeconds / d * 100);
    return '<div class="track"><div class="trackname ' + (l.kind === 'sfx' ? 'sfx' : '') + '"><b>' + l.kind.toUpperCase() + '</b>' + esc(l.name) + '</div>' +
      '<div class="lane"><button class="clip ' + (l.kind === 'sfx' ? 'sfx ' : '') + (state.layer === l.id ? 'sel' : '') + '" data-layer="' + l.id + '" style="left:' + left + '%;width:' + Math.max(1,w) + '%">' + esc(l.name) + '</button></div></div>';
  }).join('') : '<div class="muted tiny">No layers yet. Add VFX/SFX/3D layers above.</div>';
  $('tracks').innerHTML = tracksHtml;
  document.querySelectorAll('[data-layer]').forEach(function(b){
    b.onclick = function(){ selectLayer(b.getAttribute('data-layer')); };
  });
}
function setTime(t){
  if(!state.project) return;
  state.time = Math.max(0, Math.min(state.project.timeline.durationSeconds, t));
  $('scrub').value = state.time;
  $('time').textContent = state.time.toFixed(2) + ' / ' + state.project.timeline.durationSeconds.toFixed(2) + 's';
  drawVFX(state.time);
  syncAudio();
}
function play(){
  if(!state.project || !state.result) return;
  state.playing = true;
  state.last = 0;
  $('playBtn').textContent = 'Ⅱ Pause';
  state.last = performance.now();
  state.raf = requestAnimationFrame(tick);
}
function stop(){
  state.playing = false;
  cancelAnimationFrame(state.raf);
  $('playBtn').textContent = '▶ Play';
  document.querySelectorAll('#audioElements audio').forEach(function(a){ a.pause(); a.currentTime = 0; });
  setTime(0);
}
function tick(now){
  if(!state.playing) return;
  if(!state.last) state.last = now;
  var t = state.time + (now - state.last) / 1000;
  state.last = now;
  if(t > state.project.timeline.durationSeconds){
    t = 0; state.time = 0;
    document.querySelectorAll('#audioElements audio').forEach(function(a){ a.pause(); a.currentTime = 0; });
  }
  setTime(t);
  state.raf = requestAnimationFrame(tick);
}
function syncAudio(){
  if(!state.result) return;
  state.result.sfx.forEach(function(l){
    var a = l.assets.find(function(x){ return /\.(wav|wave|mp3|ogg|flac|aiff?|m4a)$/i.test(x.path); });
    if(!a) return;
    var el = document.querySelector('audio[data-audio="' + l.layerId + '"]');
    if(!el){
      el = document.createElement('audio');
      el.dataset.audio = l.layerId;
      el.src = fileUrl(a.url);
      el.preload = 'auto';
      $('audioElements').append(el);
    }
    var tt = state.time - l.startSeconds;
    if(tt >= 0 && tt < l.durationSeconds && state.playing){
      if(Math.abs(el.currentTime - tt) > .2) el.currentTime = tt;
      if(el.paused) el.play().catch(function(){});
    } else if(!el.paused) el.pause();
  });
}

// ---------------- VFX canvas ----------------
var vfxCtx, vfxImg = {};
function img(url){
  if(!vfxImg[url]){
    var i = new Image();
    i.src = fileUrl(url);
    vfxImg[url] = i;
  }
  return vfxImg[url];
}
function drawVFX(t){
  var c = $('vfxCanvas');
  var ctx = c.getContext('2d');
  ctx.clearRect(0, 0, c.width, c.height);
  if(!state.project || !state.result){
    $('vfxEmpty').classList.remove('hidden');
    return;
  }
  $('vfxEmpty').classList.add('hidden');
  var drew = false;
  state.result.vfx.forEach(function(layer){
    var p = state.project.layers.find(function(x){ return x.id === layer.layerId; });
    if(!p || t < l.startSeconds || t > l.startSeconds + l.durationSeconds) return;
    var a = l.assets.find(function(x){ return x.path.endsWith('.png'); });
    if(!a) return;
    var im = img(a.url);
    if(!im.complete || !im.naturalWidth) return;
    var q = p.params;
    if(!q) return;
    var cols = q.columns || 4, pad = q.padding || 4, res = q.resolution || 128, frames = q.frames || 24;
    var frame = Math.floor((t - l.startSeconds) * Number(q.fps || 24));
    if(l.quality && l.quality.loop) frame = frame % frames; else frame = Math.min(frames - 1, frame);
    var sx = (frame % cols) * (res + 2 * pad) + pad;
    var sy = Math.floor(frame / cols) * (res + 2 * pad) + pad;
    var scale = Math.min(c.width / res, c.height / res) * .7;
    var w = res * scale, h = res * scale;
    ctx.drawImage(im, sx, sy, res, res, (c.width - w) / 2, (c.height - h) / 2, w, h);
    drew = true;
  });
  if(!drew){
    ctx.fillStyle = '#a8b9cd';
    ctx.font = '18px system-ui';
    ctx.textAlign = 'center';
    ctx.fillText('No active rendered VFX at this playhead', c.width/2, c.height/2);
  }
}

// ---------------- 3D canvas (Three.js) ----------------
var three = {
  scene: null, camera: null, renderer: null, objects: [], selected: null,
  controls: null
};
function initThree(){
  var canvas = $('threeCanvas');
  var scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0a1019);
  scene.fog = new THREE.Fog(0x0a1019, 1, 50);
  var camera = new THREE.PerspectiveCamera(45, 16/9, 0.1, 100);
  camera.position.set(5, 5, 5);
  camera.lookAt(0,0,0);
  var renderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: true });
  renderer.setSize(canvas.clientWidth, canvas.clientHeight);
  renderer.setPixelRatio(window.devicePixelRatio);
  renderer.shadowMap.enabled = true;
  var ambient = new THREE.AmbientLight(0x404040, 2);
  scene.add(ambient);
  var dirLight = new THREE.DirectionalLight(0xffffff, 2);
  dirLight.position.set(5, 10, 7);
  dirLight.castShadow = true;
  scene.add(dirLight);
  var grid = new THREE.GridHelper(20, 20, 0x444444, 0x222222);
  scene.add(grid);
  var axes = new THREE.AxesHelper(3);
  scene.add(axes);

  var objGeom = new THREE.BoxGeometry(1,1,1);
  var objMat = new THREE.MeshStandardMaterial({ color: 0x347ed0, metalness: 0.2, roughness: 0.4 });

  function addObject(kind, pos, rot, scale){
    var geo;
    if(kind === 'box') geo = new THREE.BoxGeometry(1,1,1);
    else if(kind === 'sphere') geo = new THREE.SphereGeometry(1, 32, 32);
    else if(kind === 'cylinder') geo = new THREE.CylinderGeometry(1,1,1, 32);
    var mat = new THREE.MeshStandardMaterial({ color: 0x347ed0, metalness: 0.2, roughness: 0.4 });
    var mesh = new THREE.Mesh(geo, mat);
    mesh.position.set(pos.x, pos.y, pos.z);
    mesh.rotation.set(rot.x, rot.y, rot.z);
    mesh.scale.set(scale.x, scale.y, scale.z);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    scene.add(mesh);
    return mesh;
  }

  var controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;

  state.three = { scene: scene, camera: camera, renderer: renderer, objects: [], selected: null, controls: controls, addObject: addObject };
  animate();
}

function animate(){
  requestAnimationFrame(animate);
  if(state.three.controls) state.three.controls.update();
  if(state.three.renderer && state.three.scene && state.three.camera){
    state.three.renderer.render(state.three.scene, state.three.camera);
  }
}

// ---------------- Event wiring ----------------
document.addEventListener('DOMContentLoaded', function(){
  // --- Tab switching ---
  ['vfx','sfx','three_d'].forEach(function(ws){
    $('tab' + ws.toUpperCase()).onclick = function(){
      document.querySelectorAll('.tab').forEach(function(b){ b.classList.remove('active'); });
      $('tab' + ws.toUpperCase()).classList.add('active');
      document.querySelectorAll('.workspace').forEach(function(w){ w.classList.remove('active'); });
      $(ws).classList.add('active');
      state.ws = ws;
      renderTimeline();
      if(ws === 'three_d'){ initThreeIfNeeded(); draw3D(); }
      else if(ws === 'vfx'){ drawVFX(state.time); }
    };
  });

  // --- Project actions ---
  $('newBtn').onclick = function(){ $('modal').classList.remove('hidden'); };
  $('cancel').onclick = function(){ $('modal').classList.add('hidden'); };
  $('confirm').onclick = function(){
    createProject({
      name: $('newName').value || 'New Game Event',
      engine: $('newEngine').value,
      qualityProfile: $('newQuality').value,
      durationSeconds: Number($('newDuration').value),
      fps: Number($('newFps').value),
      template: $('template').value || undefined
    });
  };
  $('createTemplateBtn').onclick = function(){
    var t = $('template').value;
    if(!t) return msg('Choose a template first', true);
    $('modal').classList.remove('hidden');
    $('newName').value = t.replace(/-/g,' ');
    $('confirm').onclick = function(){ createProject(t); };
  };
  $('addVfxLayer').onclick = function(){ addLayer('vfx'); };
  $('addSfxLayer').onclick = function(){ addLayer('sfx'); };
  $('add3DObj').onclick = function(){
    var p = state.project;
    var kind = 'box';
    api('/api/projects/' + p.id + '/layers', {
      method: 'POST',
      body: JSON.stringify({ kind: 'three_d', preset: 'box', startSeconds: state.time, params: { posX: 0, posY: 0, posZ: 0, rotX: 0, rotY: 0, rotZ: 0, scaleX: 1, scaleY: 1, scaleZ: 1, engine: p.engine }, source: { type: 'preset', preset: 'box' } })
    }).then(function(l){ return openProject(p.id).then(function(){ selectLayer(l.id); }); });
  };
  $('saveLayer').onclick = function(){ saveLayer().catch(function(e){ msg(e.message, true); }); };
  $('deleteLayer').onclick = deleteLayer;
  $('renderBtn').onclick = renderProject;
  $('exportBtn').onclick = exportProject;
  $('playBtn').onclick = function(){ state.playing ? stop() : play(); };
  $('stopBtn').onclick = stop;
  $('scrub').oninput = function(e){ setTime(Number(e.target.value)); };

  // --- VFX editor ---
  $('vfxPreset').onchange = function(){
    var l = state.project.layers.find(function(x){ return x.id === state.layer; });
    if(l && l.source.type === 'preset') l.source.preset = $('vfxPreset').value;
  };
  ['vfxResolution','vfxFrames','vfxFps','vfxSeed','vfxColumns'].forEach(function(id){
    $(id).onchange = function(){
      var l = state.project.layers.find(function(x){ return x.id === state.layer; });
      if(l && l.source.type === 'preset') l.params[$(id).id.replace('vfx','').toLowerCase()] = Number($(id).value);
    };
  });
  $('vfxTint').oninput = function(){
    var l = state.project.layers.find(function(x){ return x.id === state.layer; });
    if(l && l.source.type === 'preset'){
      var c = $('vfxTint').value;
      l.params.tint = [parseInt(c.slice(1,3),16), parseInt(c.slice(3,5),16), parseInt(c.slice(5,7),16)];
    }
  };

  // --- SFX editor ---
  ['sfxPreset','sfxRate','sfxSeed'].forEach(function(id){
    $(id).onchange = function(){
      var l = state.project.layers.find(function(x){ return x.id === state.layer; });
      if(l && l.source.type === 'preset'){
        var key = id === 'sfxPreset' ? 'preset' : (id === 'sfxRate' ? 'sample_rate' : 'seed');
        l.params[key] = id === 'sfxSeed' ? Number($(id).value) : ($(id).value);
      }
    };
  });
  $('sfxVolume').oninput = function(){
    var l = state.project.layers.find(function(x){ return x.id === state.layer; });
    if(l) l.params.volume = Number($('sfxVolume').value);
    $('volumeValue').textContent = Number($('sfxVolume').value).toFixed(2);
  };
  $('sfxPitch').oninput = function(){
    var l = state.project.layers.find(function(x){ return x.id === state.layer; });
    if(l) l.params.pitch = Number($('sfxPitch').value);
    $('pitchValue').textContent = Number($('sfxPitch').value).toFixed(2) + '×';
  };

  // --- 3D editor ---
  ['objPosX','objPosY','objPosZ','objRotX','objRotY','objRotZ','objScaleX','objScaleY','objScaleZ'].forEach(function(id){
    $(id).onchange = function(){
      var l = state.project.layers.find(function(x){ return x.id === state.layer; });
      if(l) l.params[$(id).id.replace('obj','').toLowerCase()] = Number($(id).value);
      update3D();
    };
  });
  $('objName').onchange = function(){
    var l = state.project.layers.find(function(x){ return x.id === state.layer; });
    if(l) l.name = $('objName').value;
  };

  // --- Render / export / review ---
  $('renderBtn').onclick = renderProject;
  $('exportBtn').onclick = exportProject;
  $('approveBtn').onclick = function(){
    api('/api/projects/' + state.project.id + '/review', { method: 'POST', body: JSON.stringify({ visual: 'approved', reviewer: 'human' }) })
      .then(function(){ return openProject(state.project.id); })
      .then(function(){ msg('Human VFX review recorded'); })
      .catch(function(e){ msg(e.message, true); });
  };
  $('approveAudioBtn').onclick = function(){
    api('/api/projects/' + state.project.id + '/review', { method: 'POST', body: JSON.stringify({ audio: 'approved', reviewer: 'human' }) })
      .then(function(){ return openProject(state.project.id); })
      .then(function(){ msg('Human SFX audition recorded'); })
      .catch(function(e){ msg(e.message, true); });
  };

  // --- File import ---
  $('browseBtn').onclick = function(){ $('importFile').click(); };
  $('importFile').onchange = function(e){ uploadFiles(e.target.files); };
  $('drop').ondragover = function(e){ e.preventDefault(); $('drop').classList.add('drag'); };
  $('drop').ondragleave = function(){ $('drop').classList.remove('drag'); };
  $('drop').ondrop = function(e){ e.preventDefault(); $('drop').classList.remove('drag'); uploadFiles(e.dataTransfer.files); };

  init();
});

function exportProject(){
  api('/api/projects/' + state.project.id + '/export', { method: 'POST', body: '{}' })
    .then(function(e){
      var a = document.createElement('a');
      a.href = fileUrl(e.url);
      a.download = '';
      a.click();
      msg('ZIP64 ready · ' + size(e.bytes) + ' · ' + e.filesIncluded + ' files');
    }).catch(function(e){ msg(e.message, true); });
}

function uploadFiles(files){
  if(!state.project) return msg('Open a project first', true);
  var list = Array.from(files);
  var kind = $('importKind').value;
  $('uploadBox').classList.remove('hidden');
  var chain = Promise.resolve();
  list.forEach(function(f){
    chain = chain.then(function(){
      return new Promise(function(resolve, reject){
        var x = new XMLHttpRequest();
        x.open('POST', '/api/projects/' + state.project.id + '/assets?kind=' + encodeURIComponent(kind) + '&name=' + encodeURIComponent(f.name));
        x.setRequestHeader('Content-Type', 'application/octet-stream');
        if(TOKEN) x.setRequestHeader('Authorization', 'Bearer ' + TOKEN);
        x.upload.onprogress = function(e){ if(e.lengthComputable) $('uploadBar').style.width = (e.loaded/e.total*100) + '%'; };
        x.onload = function(){
          if(x.status >= 200 && x.status < 300) resolve();
          else { var err = 'Upload error'; try { err = JSON.parse(x.responseText).error; } catch(ee){} reject(new Error(err)); }
        };
        x.onerror = function(){ reject(new Error('Upload connection failed')); };
        x.send(f);
      });
    });
  });
  chain.then(function(){ return openProject(state.project.id); })
    .then(function(){ $('uploadBar').style.width = '100%'; $('uploadText').textContent = 'Imported ' + list.length + ' file(s)'; setTimeout(function(){ $('uploadBox').classList.add('hidden'); }, 1800); msg('Human assets imported and preserved'); })
    .catch(function(e){ msg(e.message, true); });
}

// Expose for inline handlers
window.state = state;
window.renderTimeline = renderTimeline;
window.renderProject = renderProject;
window.drawVFX = drawVFX;
window.update3D = function(){
  if(!state.three.objects) return;
  state.three.objects.forEach(function(o){
    var l = state.project.layers.find(function(x){ return x.id === o.layerId; });
    if(l && l.params){
      o.position.set(l.params.posX||0, l.params.posY||0, l.params.posZ||0);
      o.rotation.set(l.params.rotX||0, l.params.rotY||0, l.params.rotZ||0);
      o.scale.set(l.params.scaleX||1, l.params.scaleY||1, l.params.scaleZ||1);
    }
  });
};
function initThreeIfNeeded(){
  if(state.three) return;
  var canvas = $('threeCanvas');
  if(!canvas) return;
  var scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0a1019);
  scene.fog = new THREE.Fog(0x0a1019, 1, 50);
  var camera = new THREE.PerspectiveCamera(45, canvas.clientWidth/canvas.clientHeight, 0.1, 100);
  camera.position.set(5,5,5);
  camera.lookAt(0,0,0);
  var renderer = new THREE.WebGLRenderer({ canvas: canvas, antialias: true });
  renderer.setSize(canvas.clientWidth, canvas.clientHeight);
  renderer.setPixelRatio(window.devicePixelRatio);
  renderer.shadowMap.enabled = true;
  var ambient = new THREE.AmbientLight(0x404040, 2);
  scene.add(ambient);
  var dirLight = new THREE.DirectionalLight(0xffffff, 2);
  dirLight.position.set(5,10,7);
  dirLight.castShadow = true;
  scene.add(dirLight);
  var grid = new THREE.GridHelper(20, 20, 0x444444, 0x222222);
  scene.add(grid);
  var axes = new THREE.AxesHelper(3);
  scene.add(axes);
  var controls = new THREE.OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;

  state.three = { scene: scene, camera: camera, renderer: renderer, objects: [], selected: null, controls: controls };
  animateThree();
}
function animateThree(){
  requestAnimationFrame(animateThree);
  if(state.three.controls) state.three.controls.update();
  if(state.three.renderer && state.three.scene && state.three.camera){
    state.three.renderer.render(state.three.scene, state.three.camera);
  }
}
function draw3D(){
  if(!state.three || !state.project) return;
  // clear existing objects except grid/axes/lights
  state.three.objects.forEach(function(o){ state.three.scene.remove(o); });
  state.three.objects = [];
  state.project.layers.forEach(function(layer){
    if(l.kind !== 'three_d') return;
    var q = l.params || {};
    var geo = new THREE.BoxGeometry(1,1,1);
    if(q.shape === 'sphere') geo = new THREE.SphereGeometry(1, 32, 32);
    else if(q.shape === 'cylinder') geo = new THREE.CylinderGeometry(1,1,1, 32);
    var mat = new THREE.MeshStandardMaterial({ color: q.color || 0x347ed0, metalness: 0.2, roughness: 0.4 });
    var mesh = new THREE.Mesh(geo, mat);
    mesh.position.set(q.posX||0, q.posY||0, q.posZ||0);
    mesh.rotation.set(q.rotX||0, q.rotY||0, q.rotZ||0);
    mesh.scale.set(q.scaleX||1, q.scaleY||1, q.scaleZ||1);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    mesh.layerId = l.id;
    state.three.scene.add(mesh);
    state.three.objects.push(mesh);
  });
  state.three.camera.lookAt(0,0,0);
}
window.update3D = draw3D;
</script>
</body></html>