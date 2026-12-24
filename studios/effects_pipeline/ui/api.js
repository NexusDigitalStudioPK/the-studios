const TOKEN = localStorage.getItem('scultaEffectsToken') || '';
const API = '/api';

async function api(path, opts = {}) {
  opts.headers = opts.headers || {};
  if (TOKEN) {
    opts.headers['Authorization'] = 'Bearer ' + TOKEN;
  }
  if (opts.body && typeof opts.body === 'string') {
    opts.headers['Content-Type'] = 'application/json';
  }
  const res = await fetch(API + path, opts);
  const text = await res.text();
  let data = text;
  try {
    data = JSON.parse(text);
  } catch (e) {
    // keep raw text as data
  }
  if (!res.ok) {
    const msg = typeof data === 'string' ? data : (data.error || 'HTTP ' + res.status);
    throw new Error(msg);
  }
  return data;
}

function fileUrl(url) {
  if (!url) {
    return '#';
  }
  try {
    const u = new URL(url, location.href);
    if ((u.hostname === '127.0.0.1' || u.hostname === 'localhost' || u.hostname === '::1') && u.port === '8765' && location.port !== '8765') {
      u.host = location.host;
      u.protocol = location.protocol;
    }
    if (TOKEN) {
      u.searchParams.set('token', TOKEN);
    }
    return u.href;
  } catch (e) {
    return url;
  }
}

function size(n) {
  if (n < 1024) {
    return n + ' B';
  }
  if (n < 1048576) {
    return (n / 1024).toFixed(1) + ' KB';
  }
  if (n < 1073741824) {
    return (n / 1048576).toFixed(1) + ' MB';
  }
  return (n / 1073741824).toFixed(2) + ' GB';
}

export { api, fileUrl, size, TOKEN };
