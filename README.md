# Movie & Streaming Data Explorer

A beginner-friendly Python exploratory data analysis project that investigates movie ratings and commercial success.

## Questions Answered

1. Which genres get the highest ratings?
2. Does budget correlate with revenue?
3. Which decades produced the highest-rated movies?
4. What factors appear related to commercial success?

## Skills Demonstrated

- NumPy
- Pandas
- Data cleaning
- Exploratory data analysis (EDA)
- Matplotlib visualization
- Correlation analysis
- Writing data-driven conclusions

## Dataset

The intended real dataset is the **TMDB 5000 Movie Dataset**, with roughly 4,800 movies and columns such as budget, genres, popularity, release date, revenue, runtime, ratings, and vote counts.

This repository also includes a **5,000-row fallback dataset** so the project runs immediately offline. For the real portfolio version, run:

```bash
python download_data.py
```

The analysis automatically uses `data/tmdb_5000_movies.csv` when it exists.

> The included fallback CSV is generated data for immediate offline use. Use the downloaded TMDB file when presenting this as a real-data analysis project.

## Project Structure

```text
movie-streaming-data-explorer/
├── data/
│   ├── movies_fallback_5000.csv
│   └── tmdb_5000_movies.csv
├── output/
├── src/
│   └── analysis.py
├── download_data.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install packages:

```bash
pip install -r requirements.txt
```

## Run

Use the real TMDB dataset:

```bash
python download_data.py
python src/analysis.py
```

Or run immediately with the included 5,000-row fallback data:

```bash
python src/analysis.py
```

## Generated Outputs

- `01_highest_rated_genres.png`
- `02_budget_vs_revenue.png`
- `03_ratings_by_decade.png`
- `04_success_factor_correlation.png`
- `genre_rating_summary.csv`
- `decade_rating_summary.csv`
- `revenue_factor_correlations.csv`
- `top_10_movies_by_revenue.csv`
- `conclusions.txt`

## Data Cleaning

The project:

- converts release dates to datetime;
- extracts the first genre from TMDB's JSON-like genre field;
- converts analysis columns to numeric values;
- treats zero budget and zero revenue as missing;
- removes duplicate movie/date combinations;
- creates year, decade, profit, and ROI features.

## Analysis Method

### Highest-Rated Genres

Movies are grouped by primary genre. Genres with fewer than 30 movies are excluded to reduce misleading rankings from tiny samples.

### Budget vs Revenue

Movies with known positive budget and revenue are plotted on a scatter chart. Pearson correlation measures the strength of the relationship.

### Ratings by Decade

Release years are converted into decades and average ratings are compared over time.

### Commercial Success Factors

Revenue is compared with budget, popularity, average rating, vote count, and runtime.

## Limitations

- Correlation does not prove causation.
- Revenue and budget are not inflation-adjusted.
- Missing financial values can bias the analysis.
- Ratings with low vote counts may be less reliable.
- Using only the first genre simplifies multi-genre movies.

## Future Improvements

- Analyse every genre attached to each movie.
- Add Seaborn charts.
- Adjust money values for inflation.
- Build a Streamlit dashboard.
- Predict revenue with machine learning.
- Add a recommendation system.

## Data Source

TMDB 5000 Movie Dataset, originally distributed through Kaggle and mirrored in public educational repositories. Movie metadata originates from The Movie Database (TMDB).
