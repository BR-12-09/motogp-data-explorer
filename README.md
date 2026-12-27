# MotoGP Data Explorer

Who rode for Ducati in 2025? Which team did Fabio Quartararo start with? This ESIEE Paris data engineering project connects season entries to rider histories and makes them searchable through a French-language web app.

**[Open the offline demo file](docs/demo.html)** on GitHub, click **Download raw file**, then open the downloaded HTML file in a browser. It includes all **22 official riders, 11 teams and 5 manufacturers** for 2025. No installation, account or network connection is needed once downloaded.

Try `vinales` to find Maverick Viñales, `fa qua` to combine first and last name prefixes, or `93` to search by race number. Open a rider profile to see their team history and follow the link to their teammate.

![MotoGP Explorer home page with search and the first six riders](docs/home.png)

## From season entries to searchable profiles

A rider's current team can differ from the team they raced for in 2025. The collector looks up the requested season in each rider's career, keeps official entries and uses the team and number from that season.

1. **Scrapy** retrieves a season, the two category identifiers used by the roster and statistics endpoints, the teams and their riders. Five spiders write temporary JSON files.
2. **Python** checks rider identifiers, names and team references. For the 2025 season it also checks the expected grid size before publishing.
3. **Elasticsearch** indexes normalized names and race numbers using a content-based edition ID. Reimporting identical data reuses the same document IDs. **MongoDB** stores one grid per season after indexing succeeds.
4. **Flask** serves the rider and team pages and returns up to eight suggestions from `GET /api/riders?q=qua`. Search matches the start of each word and ignores case and accents.

The [team view](docs/teams.png) groups riders by team and identifies each manufacturer.

## Run locally

Use Python 3.12. Run commands from the repository root in a virtual environment. The sample app needs only Flask and its dependencies.

```bash
python -m pip install -r requirements.txt
python app.py
```

Open [the local app](http://127.0.0.1:5000/). The default mode reads the [bundled 2025 grid](sample/grid-2025.json). It searches locally and does not contact the MotoGP API.

## Run the full pipeline

On Linux or WSL with Python 3.12, Bash and Docker Compose v2, start Docker and run the following commands. The first script creates a local virtual environment. The second starts MongoDB and Elasticsearch. The third collects the 2025 grid, imports it and starts the app.

```bash
bash setup_environnement.sh
bash setup_docker.sh
bash setup_scrapping.sh 2025
```

The services bind to loopback for local development. Use ports 27017, 9200 and 5000. If a port is occupied, stop the conflicting local service first. The database services have no authentication in this local setup. Keep them private.

After the initial import, restart the app without scraping again.

```bash
.venv/bin/python app.py --live --year 2025
```

To collect the grid into `data/grid-2025.json` without writing to either database, run `.venv/bin/python -m ProjMotoGP.refresh --year 2025 --collect-only`. To stop the app, press Ctrl+C. Use `docker compose down` to stop the services and keep the named volumes.

## Tests and demo export

```bash
python -m unittest discover -s tests -v
```

The sample environment runs the app and data checks. Installing `requirements-full.txt` also enables the collector and storage tests. Tests use local fixtures and mocks. After changing the sample, templates, CSS or JavaScript, run `python export_demo.py` to rebuild the offline file before testing.

## Data and scope

The sample was collected on 26 December 2026 from the [MotoGP team feed for 2025](https://api.pulselive.motogp.com/motogp/v1/teams?categoryUuid=737ab122-76e1-4081-bedb-334caaa18c70&seasonYear=2025) and the associated rider profiles. The sample keeps rider names, countries, identifiers, teams, numbers and premier-class team histories through 2025. It excludes substitute and wild-card riders from the starting grid.

The full app also shows career totals as reported at collection time. These totals can include results after the selected year. A dash indicates missing statistics. The project was tested against the 2025 grid. Other seasons depend on the source's coverage of official entries. The provider may change its API or limit access, so the offline demo remains available independently.

Independent academic project. MotoGP and the teams retain their respective trademarks.
