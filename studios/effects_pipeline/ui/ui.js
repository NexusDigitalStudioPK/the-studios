import { api, size } from './api.js';
import { state } from './state.js';

function $(id) {
  return document.getElementById(id);
}

function esc(s) {
  return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
    return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
  });
}

function msg(t, bad) {
  const e = $('toast');
  e.textContent = t;
  e.style.borderColor = bad ? '#aa5360' : '#46668e';
  e.classList.remove('hidden');
  clearTimeout(msg.timer);
  msg.timer = setTimeout(function () { e.classList.add('hidden'); }, 4200);
}

function createProject(opts) {
  return api('/api/projects', { method: 'POST', body: JSON.stringify(opts) })
    .then(function (p) {
      $('modal').classList.add('hidden');
      return refreshProjects().then(function () { return openProject(p.id); });
    }).then(function () { msg('Project created'); })
    .catch(function (e) { msg(e.message, true); });
}

function openProject(id) {
  return api('/api/projects/' + id).then(function (p) {
    state.project = p;
    state.layer = null;
    state.result = null;
    localStorage.setItem('sculta-effects-project', id);
    return api('/api/projects/' + id + '/result').then(function (r) { state.result = r; }).catch(function () { state.result = null; });
  }).then(function () { renderProject(); renderProjects(); });
}

function renderProject() {
  const p = state.project;
  if (!p) { return; }
  $('projectTitle').textContent = p.name;
  $('engineBadge').textContent = p.engine.toUpperCase();
  $('qualityBadge').textContent = p.qualityProfile.toUpperCase();
  $('storage').textContent = size(p.storage.usedBytes) + ' / ' + size(p.storage.maxBytes);
  ['addSfxLayer', 'renderBtn', 'exportBtn'].forEach(function (id) { $(id).disabled = false; });
  renderTimeline();
  renderLibrary();
  renderResults();
  setTime(0);
}

export { $, msg, esc, createProject, openProject, renderProject };
