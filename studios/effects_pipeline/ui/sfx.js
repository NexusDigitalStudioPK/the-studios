import { api, fileUrl, size } from './api.js';
import { state } from './state.js';
import { msg, openProject, esc } from './ui.js';

function addSfxLayer() {
  const p = state.project;
  const profile = state.catalog.profiles[p.qualityProfile];
  const preset = $('sfxPreset').value;
  const params = {
    sample_rate: profile.sample_rate,
    seed: Math.floor(Math.random() * 100000),
    volume: 0.85,
    pitch: 1,
    engine: p.engine
  };
  return api('/api/projects/' + p.id + '/layers', {
    method: 'POST',
    body: JSON.stringify({
      kind: 'sfx',
      preset: preset,
      startSeconds: state.time,
      params: params
    })
  }).then(function (l) {
    return openProject(p.id).then(function () {
      selectLayer(l.id);
    });
  }).catch(function (e) {
    msg(e.message, true);
  });
}

function saveLayer() {
  const l = state.project.layers.find(function (x) { return x.id === state.layer; });
  if (!l) { return; }
  const params = Object.assign({}, l.params);
  const source = Object.assign({}, l.source);
  params.sample_rate = Number($('sfxRate').value);
  params.seed = Number($('sfxSeed').value);
  params.volume = Number($('sfxVolume').value);
  params.pitch = Number($('sfxPitch').value);
  if (source.type === 'preset') {
    source.preset = $('sfxPreset').value;
  }
  return api('/api/projects/' + state.project.id + '/layers/' + l.id, {
    method: 'PATCH',
    body: JSON.stringify({
      name: $('sfxName').value,
      startSeconds: Number($('layerStart').value),
      durationSeconds: Number($('layerDuration').value),
      params: params,
      source: source
    })
  }).then(function () {
    return openProject(state.project.id);
  }).then(function () {
    selectLayer(l.id);
    msg('Layer saved. Re-render to rebuild assets.');
  }).catch(function (e) {
    msg(e.message, true);
  });
}

function deleteLayer() {
  const id = state.layer;
  if (!id) { return; }
  return api('/api/projects/' + state.project.id + '/layers/' + id, { method: 'DELETE' })
    .then(function () {
      state.layer = null;
      return openProject(state.project.id);
    }).then(function () {
      $('editor').classList.add('hidden');
      $('noLayer').classList.remove('hidden');
      msg('Layer removed');
    }).catch(function (e) {
      msg(e.message, true);
    });
}

function renderProject() {
  const p = state.project;
  $('renderBtn').disabled = true;
  $('renderMessage').textContent = 'Render queued…';
  $('renderBar').style.width = '0%';
  return api('/api/projects/' + p.id + '/render', { method: 'POST', body: '{}' })
    .then(function (j) {
      state.job = j.id;
      return pollJob(j.id);
    }).catch(function (e) {
      $('renderBtn').disabled = false;
      msg(e.message, true);
    });
}

function pollJob(id) {
  return api('/api/projects/' + state.project.id + '/jobs/' + id).then(function (j) {
    $('renderBar').style.width = (j.progress * 100) + '%';
    let statusText;
    if (j.status === 'running') {
      statusText = 'Rendering ' + j.completed + '/' + j.total + ': ' + (j.currentLayer ? j.currentLayer.name : 'preparing') + '…';
    } else if (j.status === 'failed') {
      statusText = 'Failed: ' + j.error;
    } else {
      statusText = 'Completed ' + j.completed + ' layers.';
    }
    $('renderMessage').textContent = statusText;
    if (j.status === 'completed') {
      state.job = null;
      $('renderBtn').disabled = false;
      return openProject(state.project.id).then(function () {
        msg('Render completed');
      });
    } else if (j.status === 'failed') {
      state.job = null;
      $('renderBtn').disabled = false;
      msg(j.error, true);
    } else {
      return new Promise(function (resolve) {
        setTimeout(function () { resolve(pollJob(id)); }, 650);
      });
    }
  }).catch(function (e) {
    $('renderBtn').disabled = false;
    msg(e.message, true);
  });
}

function renderResults() {
  const el = $('assets');
  if (!state.result) {
    $('resultBadge').textContent = 'Not rendered';
    el.innerHTML = '<div class="muted tiny">Press Render to generate SFX masters/stems.</div>';
    $('approveBtn').disabled = true;
    $('approveAudioBtn').disabled = true;
    return;
  }
  const rows = [];
  const sfx = state.result.sfx || [];
  sfx.forEach(function (l) {
    const assets = l.assets || [];
    const audio = assets.find(function (a) { return /\.(wav|wave|mp3|ogg|flac|aiff?|m4a)$/i.test(a.path); });
    rows.push('<article class="result-card sfx-card"><div class="result-card-head"><span class="result-kind sfx-kind">SFX</span><b>' + esc(l.name) + '</b><span class="spacer"></span><span class="muted tiny">' + Number(l.durationSeconds || 0).toFixed(2) + 's</span></div>' +
      (audio ? '<audio class="result-audio" controls preload="none" src="' + fileUrl(a.url) + '"></audio>' : '<div class="no-preview">No browser-playable audio master found.</div>') +
      '<div class="result-assets">' + assets.map(function (a) { return '<a class="asset-link" href="' + fileUrl(a.url) + '" target="_blank"><span>' + esc(a.path.split('/').pop()) + '</span><b>' + size(a.bytes) + '</b></a>' }).join('') + '</div></article>');
  });
  el.innerHTML = rows.join('') || '<div class="muted tiny">Render completed, but no media assets were returned.</div>';
}

function renderLibrary() {
  const rows = (state.project.assets || []).map(function (a) {
    const url = '/api/projects/' + state.project.id + '/assets/' + a.path.split('/').map(encodeURIComponent).join('/');
    return '<div class="asset"><span>' + esc(a.name) + '<br><span class="muted">' + a.kind + ' · ' + size(a.bytes) + '</span></span><a href="' + url + '" target="_blank">Open ↗</a></div>';
  });
  $('library').innerHTML = rows.join('') || '<div class="muted tiny">No imported source assets yet.</div>';
}

function renderTimeline() {
  const p = state.project;
  if (!p) { return; }
  const d = p.timeline.durationSeconds;
  let rulerHtml = '';
  for (let i = 0; i <= 6; i++) {
    rulerHtml += '<span style="left:' + (i / 6 * 100) + '%;text-align:' + (i === 0 ? 'left' : i === 6 ? 'right' : 'center') + '">' + (d * i / 6).toFixed(1) + 's</span>';
  }
  $('ruler').innerHTML = rulerHtml;
  const tracksHtml = p.layers.length ? p.layers.map(function (l) {
    const left = Math.max(0, l.startSeconds / d * 100);
    const w = Math.min(100 - left, l.durationSeconds / d * 100);
    return '<div class="track"><div class="trackname ' + (l.kind === 'sfx' ? 'sfx' : '') + '"><b>' + l.kind.toUpperCase() + '</b>' + esc(l.name) + '</div>' +
      '<div class="lane"><button class="clip ' + (l.kind === 'sfx' ? 'sfx' : '') + (state.layer === l.id ? 'sel' : '') + '" data-layer="' + l.id + '" style="left:' + left + '%;width:' + Math.max(1, w) + '%">' + esc(l.name) + '</button></div></div>';
  }).join('') : '<div class="muted tiny">No layers yet. Add SFX layers above.</div>';
  $('tracks').innerHTML = tracksHtml;
  document.querySelectorAll('[data-layer]').forEach(function (b) {
    b.onclick = function () { selectLayer(b.getAttribute('data-layer')); };
  });
}

function setTime(t) {
  if (!state.project) { return; }
  state.time = Math.max(0, Math.min(state.project.timeline.durationSeconds, t));
  $('scrub').value = state.time;
  $('time').textContent = state.time.toFixed(2) + ' / ' + state.project.timeline.durationSeconds.toFixed(2) + 's';
  syncAudio();
}

function play() {
  if (!state.project || !state.result) { return; }
  state.playing = true;
  state.last = 0;
  $('playBtn').textContent = 'Ⅱ Pause';
  state.last = performance.now();
  state.raf = requestAnimationFrame(tick);
}

function stop() {
  state.playing = false;
  cancelAnimationFrame(state.raf);
  $('playBtn').textContent = '▶ Play';
  document.querySelectorAll('#audioElements audio').forEach(function (a) { a.pause(); a.currentTime = 0; });
  setTime(0);
}

function tick(now) {
  if (!state.playing) { return; }
  if (!state.last) { state.last = now; }
  const t = state.time + (now - state.last) / 1000;
  state.last = now;
  if (t > state.project.timeline.durationSeconds) {
    t = 0;
    state.time = 0;
    document.querySelectorAll('#audioElements audio').forEach(function (a) { a.pause(); a.currentTime = 0; });
  }
  setTime(t);
  state.raf = requestAnimationFrame(tick);
}

function syncAudio() {
  if (!state.result) { return; }
  state.result.sfx.forEach(function (l) {
    const a = l.assets.find(function (x) { return /\.(wav|wave|mp3|ogg|flac|aiff?|m4a)$/i.test(x.path); });
    if (!a) { return; }
    let el = document.querySelector('audio[data-audio="' + l.layerId + '"]');
    if (!el) {
      el = document.createElement('audio');
      el.dataset.audio = l.layerId;
      el.src = fileUrl(a.url);
      el.preload = 'auto';
      $('audioElements').append(el);
    }
    const tt = state.time - l.startSeconds;
    if (tt >= 0 && tt < l.durationSeconds && state.playing) {
      if (Math.abs(el.currentTime - tt) > 0.2) { el.currentTime = tt; }
      if (el.paused) { el.play().catch(function () { }); }
    } else if (!el.paused) {
      el.pause();
    }
  });
}

function selectLayer(id) {
  state.layer = id;
  const l = state.project.layers.find(function (x) { return x.id === id; });
  if (!l) { return; }
  $('noLayer').classList.add('hidden');
  $('editor').classList.remove('hidden');
  $('kindBadge').textContent = l.kind.toUpperCase();
  $('layerName').value = l.name;
  $('layerStart').value = l.startSeconds;
  $('layerDuration').value = l.durationSeconds;
  $('vfxEditor').classList.add('hidden');
  $('sfxEditor').classList.add('hidden');
  $('objEditor').classList.add('hidden');
  $('importedEditor').classList.add('hidden');
  if (source.type === 'imported') {
    $('importedEditor').classList.remove('hidden');
    $('importedSource').textContent = l.source.path || '';
    if (l.kind === 'sfx') {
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
  if (l.kind === 'sfx') {
    $('sfxEditor').classList.remove('hidden');
    const q = l.params;
    $('sfxPreset').value = l.source.preset || state.catalog.sfx[0].id;
    $('sfxRate').value = q.sample_rate;
    $('sfxSeed').value = q.seed;
    $('sfxVolume').value = q.volume;
    $('volumeValue').textContent = Number(q.volume).toFixed(2);
    $('sfxPitch').value = q.pitch;
    $('pitchValue').textContent = Number(q.pitch).toFixed(2) + '×';
  }
  renderTimeline();
}

export { api, fileUrl, size, state, addSfxLayer, saveLayer, deleteLayer, renderProject, pollJob, renderResults, renderLibrary, renderTimeline, setTime, play, stop, tick, syncAudio, selectLayer };
