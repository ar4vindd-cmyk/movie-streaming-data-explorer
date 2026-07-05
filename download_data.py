from pathlib import Path
from urllib.request import urlretrieve

URL = "https://raw.githubusercontent.com/vamshi121/TMDB-5000-Movie-Dataset/main/tmdb_5000_movies.csv"
DEST = Path(__file__).resolve().parent / "data" / "tmdb_5000_movies.csv"

print("Downloading the real TMDB 5000 movie dataset...")
urlretrieve(URL, DEST)
print(f"Saved to: {DEST}")
print("Now run: python src/analysis.py")
