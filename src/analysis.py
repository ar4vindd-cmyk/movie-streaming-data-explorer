from pathlib import Path
import ast
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)

REAL_DATA = DATA_DIR / "tmdb_5000_movies.csv"
FALLBACK_DATA = DATA_DIR / "movies_fallback_5000.csv"

def extract_genre(value):
    if pd.isna(value):
        return np.nan
    value = str(value)
    if value.startswith("["):
        try:
            items = ast.literal_eval(value)
            if items:
                return items[0].get("name", np.nan)
        except (ValueError, SyntaxError):
            return np.nan
    return value

def load_data():
    path = REAL_DATA if REAL_DATA.exists() else FALLBACK_DATA
    df = pd.read_csv(path)
    source = "Real TMDB 5000 dataset" if path == REAL_DATA else "Included 5,000-row fallback dataset"
    print(f"Using: {source}")
    print(f"Rows: {len(df):,} | Columns: {len(df.columns)}")
    return df, source

def clean_data(df):
    df = df.copy()
    df["release_date"] = pd.to_datetime(df["release_date"], errors="coerce")
    df["year"] = df["release_date"].dt.year
    df["decade"] = (df["year"] // 10 * 10).astype("Int64")
    df["primary_genre"] = df["genres"].apply(extract_genre)

    numeric_cols = ["budget", "revenue", "runtime", "popularity", "vote_average", "vote_count"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["budget_clean"] = df["budget"].replace(0, np.nan)
    df["revenue_clean"] = df["revenue"].replace(0, np.nan)
    df["profit"] = df["revenue_clean"] - df["budget_clean"]
    df["roi"] = np.where(df["budget_clean"] > 0, df["profit"] / df["budget_clean"], np.nan)
    return df.drop_duplicates(subset=["title", "release_date"])

def save_chart(filename):
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / filename, dpi=180, bbox_inches="tight")
    plt.close()

def run_analysis(df, source):
    conclusions = []

    genre_stats = (
        df.dropna(subset=["primary_genre", "vote_average"])
          .groupby("primary_genre")
          .agg(avg_rating=("vote_average", "mean"), movie_count=("title", "count"))
          .query("movie_count >= 30")
          .sort_values("avg_rating", ascending=False)
    )
    top_genres = genre_stats.head(10)
    top_genres.sort_values("avg_rating").plot(
        kind="barh", y="avg_rating", legend=False, figsize=(9, 6),
        title="Highest-Rated Movie Genres"
    )
    plt.xlabel("Average rating")
    plt.ylabel("Genre")
    save_chart("01_highest_rated_genres.png")
    conclusions.append(
        f"Highest-rated genre: {top_genres.index[0]} "
        f"(average rating {top_genres.iloc[0]['avg_rating']:.2f})."
    )

    financial = df.dropna(subset=["budget_clean", "revenue_clean"]).copy()
    financial = financial[(financial["budget_clean"] > 0) & (financial["revenue_clean"] > 0)]
    corr = financial["budget_clean"].corr(financial["revenue_clean"])
    plt.figure(figsize=(9, 6))
    plt.scatter(financial["budget_clean"]/1e6, financial["revenue_clean"]/1e6, alpha=0.35)
    plt.xlabel("Budget (USD millions)")
    plt.ylabel("Revenue (USD millions)")
    plt.title(f"Budget vs Revenue (Pearson r = {corr:.2f})")
    save_chart("02_budget_vs_revenue.png")
    conclusions.append(f"Budget and revenue have a Pearson correlation of {corr:.2f}.")

    decade_stats = (
        df.dropna(subset=["decade", "vote_average"])
          .groupby("decade")
          .agg(avg_rating=("vote_average", "mean"), movie_count=("title", "count"))
          .query("movie_count >= 30")
          .sort_index()
    )
    decade_stats.plot(kind="line", y="avg_rating", marker="o", legend=False, figsize=(9, 6),
                      title="Average Movie Rating by Decade")
    plt.xlabel("Decade")
    plt.ylabel("Average rating")
    save_chart("03_ratings_by_decade.png")
    best_decade = decade_stats["avg_rating"].idxmax()
    conclusions.append(
        f"Highest-rated decade: {int(best_decade)}s "
        f"(average rating {decade_stats.loc[best_decade, 'avg_rating']:.2f})."
    )

    factor_cols = ["revenue_clean", "budget_clean", "popularity", "vote_average", "vote_count", "runtime"]
    corr_matrix = df[factor_cols].corr(numeric_only=True)
    revenue_corr = corr_matrix["revenue_clean"].drop("revenue_clean").sort_values(ascending=False)

    plt.figure(figsize=(9, 6))
    plt.imshow(corr_matrix, aspect="auto")
    plt.xticks(range(len(factor_cols)), factor_cols, rotation=45, ha="right")
    plt.yticks(range(len(factor_cols)), factor_cols)
    plt.colorbar(label="Correlation")
    plt.title("Correlation Between Movie Success Factors")
    save_chart("04_success_factor_correlation.png")
    conclusions.append(
        f"Factor most strongly related to revenue: {revenue_corr.index[0]} "
        f"(correlation {revenue_corr.iloc[0]:.2f})."
    )

    df.dropna(subset=["revenue_clean"]).nlargest(10, "revenue_clean")[
        ["title", "revenue_clean", "budget_clean", "vote_average", "primary_genre"]
    ].to_csv(OUTPUT_DIR / "top_10_movies_by_revenue.csv", index=False)

    genre_stats.to_csv(OUTPUT_DIR / "genre_rating_summary.csv")
    decade_stats.to_csv(OUTPUT_DIR / "decade_rating_summary.csv")
    revenue_corr.to_csv(OUTPUT_DIR / "revenue_factor_correlations.csv", header=["correlation"])

    report = [
        "MOVIE & STREAMING DATA EXPLORER — FINDINGS",
        "=" * 48,
        f"Data source used: {source}",
        f"Rows after cleaning: {len(df):,}",
        "",
        "Key conclusions:",
    ] + [f"{i}. {text}" for i, text in enumerate(conclusions, 1)] + [
        "",
        "Important limitations:",
        "- Correlation does not prove causation.",
        "- Older and lower-profile movies may have fewer votes.",
        "- Missing budget/revenue values can bias financial analysis.",
        "- Raw dollar values are not adjusted for inflation.",
    ]
    (OUTPUT_DIR / "conclusions.txt").write_text("\n".join(report), encoding="utf-8")
    print("\n".join(report))
    print(f"\nCharts and tables saved to: {OUTPUT_DIR}")

if __name__ == "__main__":
    raw_df, source = load_data()
    clean_df = clean_data(raw_df)
    run_analysis(clean_df, source)
