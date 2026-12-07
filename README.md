<picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/OnsKoukiPro/INSAT-Map/Main/.github/assets/banner-dark.svg"><img src="https://raw.githubusercontent.com/OnsKoukiPro/INSAT-Map/Main/.github/assets/banner-light.svg" alt="INSAT Map · Find your way. Public campus explorer in Tunis." width="100%"></picture>

[Explore the campus ↗](https://insat-map-pied.vercel.app)

<picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/OnsKoukiPro/INSAT-Map/Main/.github/assets/stats-dark.svg"><img src="https://raw.githubusercontent.com/OnsKoukiPro/INSAT-Map/Main/.github/assets/stats-light.svg" alt="39 places · 4 categories · 22 local outlines · No account needed" width="100%"></picture>

<picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/OnsKoukiPro/INSAT-Map/Main/.github/assets/s1-dark.svg"><img src="https://raw.githubusercontent.com/OnsKoukiPro/INSAT-Map/Main/.github/assets/s1-light.svg" alt="01 / Experience · From search to place." width="100%"></picture>

<picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/OnsKoukiPro/INSAT-Map/Main/.github/assets/pipeline-dark.svg"><img src="https://raw.githubusercontent.com/OnsKoukiPro/INSAT-Map/Main/.github/assets/pipeline-light.svg" alt="Search, choose a place, locate its pin, open external directions." width="100%"></picture>

<a href="https://insat-map-pied.vercel.app"><img src=".github/assets/campus-desktop.png" alt="INSAT Map desktop: searchable campus places and an attributed OpenStreetMap background" width="100%"></a>

<picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/OnsKoukiPro/INSAT-Map/Main/.github/assets/s2-dark.svg"><img src="https://raw.githubusercontent.com/OnsKoukiPro/INSAT-Map/Main/.github/assets/s2-light.svg" alt="02 / Open campus data · A campus, mapped." width="100%"></picture>

<picture><source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/OnsKoukiPro/INSAT-Map/Main/.github/assets/coverage-dark.svg"><img src="https://raw.githubusercontent.com/OnsKoukiPro/INSAT-Map/Main/.github/assets/coverage-light.svg" alt="39 public places: 14 studies, 11 campus life, 10 green spaces and 4 services." width="100%"></picture>

> Public OpenStreetMap snapshot. Place names and coordinates may change. Directions open an external planner.

<details>
<summary>Run it</summary>

```bash
git clone https://github.com/OnsKoukiPro/INSAT-Map.git
cd INSAT-Map
python -m http.server 4173 --directory public
```

Open **http://localhost:4173**. No API key, account or database needed. Background map tiles require internet.

```bash
node scripts/verify.mjs
```

</details>

<details>
<summary>Deployment, data & original project</summary>

Vercel serves **public/** from branch **Main**, using the repository's `vercel.json`. No build step.

| Source | Role |
| :-- | :-- |
| [Campus snapshot](public/data/campus.json) | Source-linked OSM places and outlines · ODbL |
| [Deployment notes](docs/deployment.md) | Recovery, hosting and legacy limitations |
| [Original ArcGIS export](https://github.com/OnsKoukiPro/INSAT-Map/tree/fc5a93fdb7/cdn/1) | Historical Experience Builder version |

The original PHP/MySQL account and comment flows remain archived outside the public deployment. The original ArcGIS map is inaccessible publicly; this demo uses OpenStreetMap.

Leaflet: BSD-2-Clause. JetBrains Mono & Outfit: SIL OFL. Tool logos: [Simple Icons](https://simpleicons.org/), CC0. Map data and screenshot: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright).

</details>
