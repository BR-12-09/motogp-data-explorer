# MotoGP Data Explorer

Type `vinales` or `12` to find Maverick Viñales. His profile shows that he rode for Aprilia Racing in 2024 and Red Bull KTM Tech3 in 2025, with the same race number both years.

I chose MotoGP for a web scraping assignment at ESIEE Paris. The French interface covers the 2025 grid, with 22 full-time riders, 11 teams and 5 manufacturers.

**[Try the offline demo](docs/demo.html)**. Click **Download raw file** on GitHub and open the saved HTML in a browser. Try `fa qua` to find Fabio Quartararo, or browse the [teams](docs/teams.png).

![Search by name or race number on the 2025 grid](docs/home.png)

## Keeping the right team after a transfer

A rider’s current profile can change long after a season ends. The [collector](ProjMotoGP/spiders/riders.py) looks up the requested year in the rider’s career history and takes the team and number from that entry. It keeps official riders and leaves out substitutes and wild cards.

Five Scrapy spiders collect the season, category identifiers, teams and rider profiles. The [import](ProjMotoGP/refresh.py) checks for duplicate riders and missing teams. For 2025 it also checks the grid size.

The full app uses MongoDB for season records and Elasticsearch for prefix search. The [indexer](ProjMotoGP/storage.py) derives document IDs from the data and the rider ID, so importing the same grid twice keeps a single entry per rider. Flask returns up to eight suggestions as you type.

## Run with the saved grid

From the repository root in a Python 3.12 virtual environment, run the following commands.

```bash
python -m pip install -r requirements.txt
python app.py
```

Open [the local app](http://127.0.0.1:5000/). This mode reads the [2025 sample](sample/grid-2025.json) and searches it in memory.

<details>
<summary>Collect the data and run with MongoDB and Elasticsearch</summary>

On Linux or WSL, start Docker and use Bash, Python 3.12 and Docker Compose v2.

```bash
bash setup_environnement.sh
bash setup_docker.sh
bash setup_scrapping.sh 2025
```

These scripts create a virtual environment, start both databases, import the season and launch Flask. The databases use loopback ports 27017 and 9200 without authentication. Keep this setup local.

To restart the app with an existing import, use `.venv/bin/python app.py --live --year 2025`. For a JSON export only, run `.venv/bin/python -m ProjMotoGP.refresh --year 2025 --collect-only`. The output is `data/grid-2025.json`.

Press Ctrl+C to stop Flask. Run `docker compose down` to stop the services and keep the database volumes.

</details>

<details>
<summary>Tests and HTML export</summary>

Run `python -m unittest discover -s tests -v`. The Flask-only environment runs the app checks. Install `requirements-full.txt` to include the collector and storage tests. After editing the sample, templates, CSS or JavaScript, run `python export_demo.py` to refresh the offline file.

</details>

## Data source

I used the [MotoGP team feed](https://api.pulselive.motogp.com/motogp/v1/teams?categoryUuid=737ab122-76e1-4081-bedb-334caaa18c70&seasonYear=2025) and rider profiles for the snapshot dated 26 December 2026. Team histories stop at 2025. The full app also shows career totals as of collection, which may include later races. A dash means the statistic was unavailable.

Only the 2025 grid has been tested. The API can change. This is an independent student project.
