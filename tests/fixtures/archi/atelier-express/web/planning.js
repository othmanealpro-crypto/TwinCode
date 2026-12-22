async function lireJson(url, options = {}) {
  const r = await fetch(url, { credentials: 'include', ...options });
  return r.json();
}
lireJson('/api/reservations');
lireJson('/api/reservations/' + id + '/confirmer', { method: 'POST' });
fetch('/api/reservations' + filtre);
