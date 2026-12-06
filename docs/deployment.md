# Deployment and project recovery

## What failed

The old root page referenced `cdn/6/jimu-core/init.js`, which returned 404. The current repository contained neither that runtime nor its configuration. `Carte Insat Final` was a Git link without a `.gitmodules` entry; cloning did not restore its files. Two entry pages also differed only by case (`Index.html` and `index.html`), causing collisions on Windows.

An older Experience Builder export remains in commit `fc5a93fdb7`, under `cdn/1/`. Its map configuration references ArcGIS item `21bbf6775060430a9a13e41da9e46708`. During recovery, both the public ArcGIS endpoint and its configured organization returned “Item does not exist or is inaccessible.” Restoring runtime files alone would not restore that map.

## Public replacement

`public/` contains a standalone Leaflet map, locally bundled fonts and library assets, and an attributed OpenStreetMap campus snapshot. Search, categories, place links and campus outlines use local data. Background tiles require a network connection. If tiles fail, local outlines and places remain usable. Directions open an external OpenStreetMap planner; the application does not calculate indoor or campus walking routes.

The snapshot records its retrieval date, original bounding-box URL, ODbL license and individual feature source links in `public/data/campus.json`. It is a public-map snapshot, not a verified room directory. Data corrections should retain attribution and stable OSM IDs.

## Vercel

The repository's `vercel.json` selects framework **Other**, no installation or build command, and output directory `public`. Set the Vercel project's Root Directory to the repository root, and connect production to branch `Main`. Deployment needs no environment variables, database or ArcGIS key.

```bash
python -m http.server 4173 --directory public
node scripts/verify.mjs
```

Only `public/` is published. Original PHP, SQL, forms and mail integration remain outside that directory for historical reference. Their authentication, database and mail flows are not provided by the public demo. They require separate repair and PHP/MySQL hosting before reuse.

An embedded SMTP password was removed from the current PHP source. It remains in Git history and must be revoked with the mail provider. Replacement credentials belong in environment variables. Removing the current literal does not revoke the original credential.

## Asset attribution

- Leaflet 1.9.4: BSD-2-Clause; license in `public/vendor/leaflet/LICENSE`.
- OpenStreetMap contributors: ODbL; attribution appears on the map and individual places link to source nodes.
- JetBrains Mono and Outfit: SIL Open Font License; licenses in `public/fonts/`.
- The original project supplies the INSAT logo. It identifies the institution; the demo does not claim institutional endorsement.
