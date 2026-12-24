import { api, fileUrl, size, TOKEN } from './api.js';
import { state } from './state.js';
import { $, msg, esc, createProject, openProject, renderProject } from './ui.js';
import { addSfxLayer, saveLayer, deleteLayer, renderTimeline, setTime, play, stop, syncAudio, selectLayer } from './sfx.js';

function init() {
  const qs = new URLSearchParams(location.search);
  if (qs.get('token')) {
    localStorage.setItem('scultaEffectsToken', TOKEN);
    history.replaceState(null, '', location.pathname);
  }
  api('/api/catalog').then(function (c) {
    state.catalog = c;
    $('templateCount').textContent = c.templates.length;
    c.templates.forEach(function (t) {
      var o = document.createElement('option');
      o.value = t.id;
      o.textContent = t.id.replace(/-/g, ' ');
      $('template').append(o);
    });
    c.sfx.forEach(function (v) {
      var o = document.createElement('option');
      o.value = v.id;
      o.textContent = v.id;
      $('sfxPreset').append(o);
    });
    $('serverStatus').textContent = 'Local pipeline online';
    return refreshProjects();
  }).then(function () {
    var id = localStorage.getItem('sculta-effects-project');
    if (id && state.projects.some(function (p) { return p.id === id; })) {
      return openProject(id);
    }
    if (state.projects.length) {
      return openProject(state.projects[0].id);
    }
  }).catch(function (e) {
    $('serverStatus').textContent = 'Offline';
    msg(e.message, true);
  });
}

function refreshProjects() {
  return api('/api/projects').then(function (d) {
    state.projects = d.projects;
    renderProjects();
  });
}

function renderProjects() {
  var el = $('projects');
  el.innerHTML = state.projects.length ? state.projects.map(function (p) {
    return '<button class="project ' + (state.project && state.project.id === p.id ? 'active' : '') + '" data-project="' + p.id + '"><b>' + esc(p.name) + '</b><small>' + esc(p.engine) + ' · ' + p.layerCount + ' layers · ' + size(p.storageBytes) + '</small></button>';
  }).join('') : '<div class="muted tiny">No projects yet. Create one to start.</div>';
  document.querySelectorAll('[data-project]').forEach(function (b) {
    b.onclick = function () { openProject(b.getAttribute('data-project')); };
  });
}

document.addEventListener('DOMContentLoaded', function () {
  ['vfx', 'sfx', 'three_d'].forEach(function (ws) {
    var btn = $('tab' + ws.toUpperCase());
    if (btn) {
      btn.onclick = function () {
        document.querySelectorAll('.tab').forEach(function (b) { b.classList.remove('active'); });
        $(ws.toUpperCase()).classList.add('active');
        document.querySelectorAll('.workspace').forEach(function (w) { w.classList.remove('active'); });
        $(ws).classList.add('active');
        state.ws = ws;
        renderTimeline();
      };
    }
  });

  $('newBtn').onclick = function () {
    $('modal').classList.remove('hidden');
  };
  $('cancel').onclick = function () {
    $('modal').classList.add('hidden');
  };
  $('confirm').onclick = function () {
    createProject({
      name: $('newName').value || 'New Game Event',
      engine: $('newEngine').value,
      qualityProfile: $('newQuality').value,
      durationSeconds: Number($('newDuration').value),
      fps: Number($('newFps').value),
      template: $('template').value || undefined
    });
  };
  $('createTemplateBtn').onclick = function () {
    var t = $('template').value;
    if (!t) { return msg('Choose a template first', true); }
    $('modal').classList.remove('hidden');
    $('newName').value = t.replace(/-/g, ' ');
    $('confirm').onclick = function () { createProject(t); };
  };
  $('addSfxLayer').onclick = function () { addSfxLayer(); };
  $('renderBtn').onclick = renderProject;
  $('exportBtn').onclick = exportProject;
  $('playBtn').onclick = function () { state.playing ? stop() : play(); };
  $('stopBtn').onclick = stop;
  $('scrub').oninput = function (e) { setTime(Number(e.target.value)); };
  $('sfxPreset').onchange = function () {
    var l = state.project.layers.find(function (x) { return x.id === state.layer; });
    if (l && l.source.type === 'preset') { l.source.preset = $('sfxPreset').value; }
  };
  ['sfxRate', 'sfxSeed'].forEach(function (id) {
    $(id).onchange = function () {
      var l = state.project.layers.find(function (x) { return x.id === state.layer; });
      if (l && l.source.type === 'preset') {
        var key = id === 'sfxPreset' ? 'preset' : (id === 'sfxSeed' ? 'seed' : 'sample_rate');
        l.params[key] = id === 'sfxSeed' ? Number($(id).value) : $(id).value;
      }
    };
  });
  $('sfxVolume').oninput = function () {
    var l = state.project.layers.find(function (x) { return x.id === state.layer; });
    if (l) { l.params.volume = Number($('sfxVolume').value); }
    $('volumeValue').textContent = Number($('sfxVolume').value).toFixed(2);
  };
  $('sfxPitch').oninput = function () {
    var l = state.project.layers.find(function (x) { return x.id === state.layer; });
    if (l) { l.params.pitch = Number($('sfxPitch').value); }
    $('pitchValue').textContent = Number($('sfxPitch').value).toFixed(2) + '×';
  };
  $('saveLayer').onclick = function () { saveLayer().catch(function (e) { msg(e.message, true); }); };
  $('deleteLayer').onclick = deleteLayer;

  $('browseBtn').onclick = function () { $('importFile').click(); };
  $('importFile').onchange = function (e) { uploadFiles(e.target.files); };
  $('drop').ondragover = function (e) { e.preventDefault(); $('drop').classList.add('drag'); };
  $('drop').ondragleave = function () { $('drop').classList.remove('drag'); };
  $('drop').ondrop = function (e) { e.preventDefault(); $('drop').classList.remove('drag'); uploadFiles(e.dataTransfer.files); };

  init();
});

function exportProject() {
  api('/api/projects/' + state.project.id + '/export', { method: 'POST', body: '{}' })
    .then(function (e) {
      var a = document.createElement('a');
      a.href = fileUrl(e.url);
      a.download = '';
      a.click();
      msg('ZIP64 ready · ' + size(e.bytes) + ' · ' + e.filesIncluded + ' files');
    }).catch(function (e) { msg(e.message, true); });
}

function uploadFiles(files) {
  if (!state.project) { return msg('Open a project first', true); }
  var list = Array.from(files);
  var kind = $('importKind').value;
  $('uploadBox').classList.remove('hidden');
  var chain = Promise.resolve();
  list.forEach(function (f) {
    chain = chain.then(function () {
      return new Promise(function (resolve, reject) {
        var x = new XMLHttpRequest();
        x.open('POST', '/api/projects/' + state.project.id + '/assets?kind=' + encodeURIComponent(kind) + '&name=' + encodeURIComponent(f.name));
        x.setRequestHeader('Content-Type', 'application/octet-stream');
        if (TOKEN) { x.setRequestHeader('Authorization', 'Bearer ' + TOKEN); }
        x.upload.onprogress = function (e) { if (e.lengthComputable) { $('uploadBar').style.width = (e.loaded / e.total * 100) + '%'; }; };
        x.onload = function () {
          if (x.status >= 200 && x.status < 300) { resolve(); }
          else { var err = 'Upload error'; try { err = JSON.parse(x.responseText).error; } catch (ee) { } reject(new Error(err)); }
        };
        x.onerror = function () { reject(new Error('Upload connection failed')); };
        x.send(f);
      });
    });
  });
  chain.then(function () { return openProject(state.project.id); })
    .then(function () {
      $('uploadBar').style.width = '100%';
      $('uploadText').textContent = 'Imported ' + list.length + ' file(s)';
      setTimeout(function () { $('uploadBox').classList.add('hidden'); }, 1800);
      msg('Human assets imported and preserved');
    }).catch(function (e) { msg(e.message, true); });
}