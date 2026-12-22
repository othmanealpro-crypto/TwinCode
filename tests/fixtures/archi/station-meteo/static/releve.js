const complet = true;
fetch(`/api/releve${complet ? '?complet=1' : ''}`);
fetch('/api/mesure', { method: 'POST' });
