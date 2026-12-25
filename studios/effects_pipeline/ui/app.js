(function () {
  'use strict';
  const $ = (id) => document.getElementById(id);
  const token = new URLSearchParams(location.search).get('token') || '';
  let project = null;

  function say(text, bad) {
    $('status').textContent = text;
    $('status').className = bad ? 'bad' : '';
  }

  async function api(path, method, body) {
    const headers = {};
    if (token) headers.Authorization = 'Bearer ' + token;
    if (body) headers['Content-Type'] = 'application/json';
    const res = await fetch('/api' + path, { method: method || 'GET', headers, body: body && JSON.stringify(body) });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || 'HTTP ' + res.status);
    return data;
  }

  // The server may return URLs for another host or port, so keep only the path.
  function fileUrl(url) {
    const u = new URL(url, location.href);
    return u.pathname + (token ? '?token=' + encodeURIComponent(token) : '');
  }

  function resetAudio() {
    $('audio').pause();
    $('audio').removeAttribute('src');
    $('play').disabled = $('stop').disabled = true;
    $('wave').getContext('2d').clearRect(0, 0, $('wave').width, $('wave').height);
  }

  async function listProjects() {
    const data = await api('/projects');
    $('projects').replaceChildren(new Option('Open a project…', ''),
      ...data.projects.map((p) => new Option(p.name, p.id)));
    if (project) $('projects').value = project.id;
  }

  async function open(id) {
    resetAudio();
    project = await api('/projects/' + id);
    $('layers').replaceChildren(...project.layers.map((layer) => {
      const item = document.createElement('li');
      const remove = document.createElement('button');
      remove.textContent = 'Remove';
      remove.onclick = run(async () => {
        await api('/projects/' + project.id + '/layers/' + layer.id, 'DELETE');
        await open(project.id);
      });
      item.append(layer.name + ' ', remove);
      return item;
    }));
    const hasSfx = project.layers.some((l) => l.kind === 'sfx');
    $('add').disabled = false;
    $('render').disabled = !hasSfx;
    $('export').disabled = true;
    if (project.render && project.render.status === 'rendered') await showResult();
  }

  async function showResult() {
    const result = await api('/projects/' + project.id + '/result');
    const assets = result.sfx.flatMap((l) => l.assets);
    const wav = result.mixdown || assets.find((a) => a.path.endsWith('.wav'));
    if (!wav) throw new Error('Render finished but produced no WAV file');
    const url = fileUrl(wav.url);
    $('audio').src = url;
    const bytes = await (await fetch(url)).arrayBuffer();
    const context = new AudioContext();
    const samples = (await context.decodeAudioData(bytes)).getChannelData(0);
    await context.close();
    draw(samples);
    $('play').disabled = $('stop').disabled = $('export').disabled = false;
  }

  function draw(samples) {
    const canvas = $('wave');
    const g = canvas.getContext('2d');
    const step = Math.max(1, Math.floor(samples.length / canvas.width));
    const mid = canvas.height / 2;
    g.clearRect(0, 0, canvas.width, canvas.height);
    g.fillStyle = '#58a6ff';
    for (let x = 0; x < canvas.width; x++) {
      let peak = 0;
      for (let i = x * step; i < (x + 1) * step && i < samples.length; i++) {
        peak = Math.max(peak, Math.abs(samples[i]));
      }
      g.fillRect(x, mid - peak * mid, 1, Math.max(1, peak * canvas.height));
    }
  }

  function run(action) {
    return async () => {
      try {
        await action();
      } catch (error) {
        say(error.message, true);
      }
    };
  }

  $('create').onclick = run(async () => {
    project = await api('/projects', 'POST', { name: $('name').value.trim() || 'My sound', engine: 'roblox', durationSeconds: 3 });
    await listProjects();
    await open(project.id);
    say('Project created');
  });

  $('projects').onchange = run(async () => {
    if ($('projects').value) await open($('projects').value);
  });

  $('add').onclick = run(async () => {
    await api('/projects/' + project.id + '/layers', 'POST', { kind: 'sfx', preset: $('preset').value });
    await open(project.id);
    say('Sound added. Press Render.');
  });

  $('render').onclick = run(async () => {
    $('render').disabled = true;
    say('Rendering…');
    try {
      let job = await api('/projects/' + project.id + '/render', 'POST', {});
      while (job.status === 'queued' || job.status === 'running') {
        await new Promise((done) => setTimeout(done, 400));
        job = await api('/jobs/' + job.id);
      }
      if (job.status === 'failed') throw new Error(job.error || 'Render failed');
      await open(project.id);
      say('Render complete');
    } finally {
      $('render').disabled = false;
    }
  });

  $('play').onclick = run(() => $('audio').play());
  $('stop').onclick = () => {
    $('audio').pause();
    $('audio').currentTime = 0;
  };

  $('export').onclick = run(async () => {
    const file = await api('/projects/' + project.id + '/export', 'POST', {});
    const link = document.createElement('a');
    link.href = fileUrl(file.url);
    link.download = '';
    link.click();
    say('ZIP exported');
  });

  run(async () => {
    const catalog = await api('/catalog');
    $('preset').replaceChildren(...catalog.sfx.map((s) => new Option(s.id, s.id)));
    await listProjects();
    say('Ready. Create or open a project.');
  })();
})();