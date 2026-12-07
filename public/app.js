/* Public campus explorer. Coordinates and names come from the bundled OSM snapshot. */
const $ = (id) => document.getElementById(id);
const categories = ['Tous', 'Études', 'Services', 'Vie étudiante', 'Espaces verts'];
const paths = {
  'Études': '<path d="m2 9 10-5 10 5-10 5-10-5Zm4 2v7c4 3 8 3 12 0v-7M22 9v8"/>',
  'Services': '<path d="M4 21V6h16v15M2 21h20M9 21v-5h6v5M8 10h1m6 0h1M8 13h1m6 0h1M9 6V3h6v3"/>',
  'Vie étudiante': '<circle cx="9" cy="7" r="3"/><path d="M2 21v-3a7 7 0 0 1 14 0v3M16 4a3 3 0 0 1 0 6m3 4a5 5 0 0 1 3 4v3"/>',
  'Espaces verts': '<path d="M12 21V11m0 6C2 18 2 5 3 3c9 0 10 7 9 14Zm1-3c-1-6 5-10 8-9 1 6-2 11-8 9Z"/>',
};
let places = [], activeCategory = 'Tous', selectedId = null, map, markers, userMarker;
const normalize = (value) => value.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
const icon = (category) => `<svg viewBox="0 0 24 24" aria-hidden="true">${paths[category]}</svg>`;
const status = (message) => { $('map-status').textContent = message; };
const pin = (selected) => L.divIcon({ className: `campus-pin${selected ? ' selected' : ''}`, iconSize: selected ? [15,15] : [11,11], iconAnchor: selected ? [7.5,7.5] : [5.5,5.5] });

function render() {
  const query = normalize($('search').value.trim());
  const visible = places.filter(p => (activeCategory === 'Tous' || p.category === activeCategory) && normalize(`${p.name} ${p.category}`).includes(query));
  $('result-count').textContent = `${visible.length} lieu${visible.length > 1 ? 'x' : ''}`;
  $('places').replaceChildren();
  if (markers) markers.clearLayers();
  visible.forEach(place => {
    const button = document.createElement('button');
    button.type = 'button'; button.className = 'place'; button.dataset.id = place.id;
    button.setAttribute('aria-pressed', String(place.id === selectedId));
    button.innerHTML = `<span class="place-icon">${icon(place.category)}</span><span><span class="place-title"></span><span class="category-label"></span></span><span class="place-arrow" aria-hidden="true">↗</span>`;
    button.querySelector('.place-title').textContent = place.name;
    button.querySelector('.category-label').textContent = place.category;
    button.addEventListener('click', () => select(place));
    $('places').append(button);
    if (markers) {
      const label = document.createElement('span'); label.textContent = place.name;
      L.marker([place.lat, place.lon], { icon: pin(place.id === selectedId), title: place.name, alt: place.name })
        .bindTooltip(label).on('click', () => select(place)).addTo(markers);
    }
  });
  if (!visible.length) {
    const empty = document.createElement('p'); empty.className = 'empty';
    empty.textContent = 'Aucun lieu trouvé. Essayez un autre nom ou une autre catégorie.';
    $('places').append(empty);
  }
  if (selectedId && !visible.some(p => p.id === selectedId)) closeDetail();
}

function closeDetail() {
  selectedId = null; $('detail').hidden = true;
  history.replaceState(null, '', `${location.pathname}${location.search}`);
}

function select(place, move = true) {
  selectedId = place.id;
  history.replaceState(null, '', `#lieu=${encodeURIComponent(place.id)}`);
  const detail = $('detail'); detail.hidden = false;
  detail.innerHTML = '<button class="close" type="button" aria-label="Fermer le lieu">×</button><span class="category-label"></span><h2></h2><p class="coordinates"></p><div class="actions"><a target="_blank" rel="noopener noreferrer">Itinéraire ↗</a><button type="button">Copier le lien</button></div><a class="data-link" target="_blank" rel="noopener noreferrer">Voir la source OpenStreetMap ↗</a>';
  detail.querySelector('.category-label').textContent = place.category;
  detail.querySelector('h2').textContent = place.name;
  detail.querySelector('.coordinates').textContent = `${place.lat.toFixed(5)}° N · ${place.lon.toFixed(5)}° E`;
  detail.querySelector('.actions a').href = `https://www.openstreetmap.org/directions?engine=fossgis_osrm_car&to=${place.lat}%2C${place.lon}`;
  detail.querySelector('.data-link').href = place.source;
  detail.querySelector('.close').addEventListener('click', () => { closeDetail(); render(); });
  detail.querySelector('.actions button').addEventListener('click', async (event) => {
    try { await navigator.clipboard.writeText(location.href); event.target.textContent = 'Lien copié'; }
    catch { status('Copiez le lien dans la barre d’adresse pour partager ce lieu.'); }
  });
  render();
  if (map && move) {
    map.setView([place.lat, place.lon], 19, { animate: !matchMedia('(prefers-reduced-motion: reduce)').matches });
  }
}

function restoreSelection() {
  const id = new URLSearchParams(location.hash.slice(1)).get('lieu');
  const place = places.find(p => p.id === id);
  if (place) {
    $('search').value = ''; activeCategory = 'Tous';
    document.querySelectorAll('#filters button').forEach(b => b.setAttribute('aria-pressed', String(b.textContent === 'Tous')));
    select(place);
  } else { closeDetail(); render(); }
}

async function init() {
  try {
    const response = await fetch('/data/campus.json');
    if (!response.ok) throw new Error('Campus data unavailable');
    const data = await response.json(); places = data.places;
    categories.forEach(category => {
      const button = document.createElement('button'); button.type = 'button'; button.textContent = category;
      button.setAttribute('aria-pressed', String(category === activeCategory));
      button.addEventListener('click', () => {
        activeCategory = category;
        document.querySelectorAll('#filters button').forEach(b => b.setAttribute('aria-pressed', String(b === button)));
        render();
      });
      $('filters').append(button);
    });
    $('search').addEventListener('input', render);
    $('reset').addEventListener('click', () => {
      $('search').value = ''; activeCategory = 'Tous'; closeDetail();
      document.querySelectorAll('#filters button').forEach(b => b.setAttribute('aria-pressed', String(b.textContent === 'Tous')));
      render(); if(map) map.fitBounds(data.bounds, { padding:[30,30] });
    });
    if (typeof L !== 'undefined') {
      map = L.map('map', { zoomControl:false, minZoom: 3 });
      L.control.zoom({ position:'topright' }).addTo(map);
      L.control.scale({ imperial:false, position:'bottomleft' }).addTo(map);
      const tiles = L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom:19, attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors',
      }).addTo(map);
      let tileFailed = false;
      tiles.on('tileerror', () => { tileFailed = true; status('Fond de carte indisponible. Les lieux et contours du campus restent visibles.'); });
      tiles.on('loading', () => { tileFailed = false; });
      tiles.on('load', () => { if(!tileFailed) status('Explorez le campus · Sélectionnez un lieu'); });
      L.geoJSON(data.geometry, { interactive:false, style:feature => ({ color: feature.properties.kind === 'campus' ? '#23594c' : '#837c6b', weight: feature.properties.kind === 'campus' ? 1.5 : 1, fillColor:'#ccc8b5', fillOpacity:feature.properties.kind === 'campus' ? .03 : .22, dashArray:feature.properties.kind === 'campus' ? '5 5' : null }) }).addTo(map);
      markers = L.layerGroup().addTo(map);
      map.fitBounds(data.bounds, { padding:[30,30] });
      $('home').addEventListener('click', () => map.fitBounds(data.bounds, { padding:[30,30] }));
      $('locate').addEventListener('click', () => {
        if (!navigator.geolocation) { status('Géolocalisation indisponible dans ce navigateur.'); return; }
        status('Recherche de votre position…');
        navigator.geolocation.getCurrentPosition(position => {
          const point = [position.coords.latitude, position.coords.longitude];
          if(userMarker) map.removeLayer(userMarker);
          userMarker = L.circleMarker(point, { radius:7, color:'#fff', weight:2, fillColor:'#23594c', fillOpacity:1 }).addTo(map).bindTooltip('Votre position');
          map.setView(point, 17); status('Position affichée pour cette session.');
        }, () => status('Position indisponible ou accès refusé. Vous pouvez explorer la carte librement.'), { timeout:10000, maximumAge:60000 });
      });
    } else {
      $('home').disabled = $('locate').disabled = true;
      status('Carte indisponible. Recherchez un lieu puis ouvrez son lien OpenStreetMap.');
    }
    render(); restoreSelection();
    window.addEventListener('hashchange', restoreSelection);
    document.addEventListener('keydown', event => { if(event.key === 'Escape') { closeDetail(); render(); } });
  } catch {
    $('result-count').textContent = 'Données indisponibles';
    $('places').textContent = 'Rechargez la page pour réessayer.';
    status('Impossible de charger les lieux du campus.');
    $('home').disabled = $('locate').disabled = true;
  }
}
init();
