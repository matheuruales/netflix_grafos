
import csv, random, os
from pathlib import Path

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)


users = [f"User_{i:02d}" for i in range(1, 51)]


titles = [
    ("Shadow Heist", 2021, "Action|Thriller", "P. Pascal|A. Taylor-Joy", "16+"),
    ("Love at Noon", 2020, "Romance|Comedy", "Z. Zendaya|T. Holland", "13+"),
    ("Deep Signal", 2023, "Sci-Fi|Thriller", "J. Boyega|G. Gadot", "16+"),
    ("Wild North", 2019, "Adventure|Drama", "L. DiCaprio|F. Pugh", "13+"),
    ("Neon Nights", 2022, "Action|Crime", "K. Reeves|A. de Armas", "16+"),
    ("Tiny Giants", 2018, "Documentary|Nature", "D. Attenborough", "ALL"),
    ("Echoes of War", 2021, "Drama|History", "C. Blanchett|A. Hopkins", "13+"),
    ("Byte Dreams", 2024, "Sci-Fi|Drama", "T. Holland|F. Pugh", "16+"),
    ("Crimson Joke", 2017, "Comedy", "R. Reynolds|S. Hayek", "16+"),
    ("Blue Harbor", 2019, "Mystery|Drama", "E. Blunt|C. Murphy", "13+"),
    ("Solar Divide", 2024, "Sci-Fi|Action", "C. Hemsworth|E. Clarke", "16+"),
    ("Midnight Bloom", 2020, "Romance|Drama", "E. Stone|R. Gosling", "13+"),
    ("Digital Hearts", 2023, "Romance|Sci-Fi", "Z. Zendaya|T. Holland", "13+"),
    ("Frozen Sky", 2021, "Adventure|Fantasy", "C. Hemsworth|G. Gadot", "13+"),
    ("City Pulse", 2022, "Crime|Thriller", "J. Isaac|A. de Armas", "16+"),
    ("Echo Chamber", 2018, "Documentary|Politics", "D. Attenborough|G. Clooney", "ALL"),
    ("Neural Tide", 2024, "Sci-Fi|Thriller", "C. Murphy|F. Pugh", "16+"),
    ("Crimson Shore", 2019, "Mystery|Horror", "R. Pattinson|A. Taylor-Joy", "18+"),
    ("Quantum Rain", 2024, "Sci-Fi|Action", "J. Boyega|E. Clarke", "16+"),
    ("Autumn Strings", 2020, "Music|Drama", "F. Pugh|E. Stone", "13+"),
    ("Iron Valley", 2019, "Western|Adventure", "C. Eastwood|K. Reeves", "16+"),
    ("Ocean Veil", 2021, "Fantasy|Drama", "C. Blanchett|E. Blunt", "13+"),
    ("Blaze Horizon", 2023, "Action|War", "C. Hemsworth|P. Pascal", "16+"),
    ("Silent Grove", 2018, "Horror|Thriller", "E. Clarke|A. Taylor-Joy", "18+"),
    ("Emerald Path", 2022, "Drama|Mystery", "E. Stone|R. Reynolds", "13+"),
    ("Frost Line", 2024, "Adventure|Sci-Fi", "J. Boyega|F. Pugh", "16+"),
    ("Crimson Reign", 2023, "Action|Fantasy", "K. Reeves|Z. Zendaya", "16+"),
    ("Steel Mirage", 2021, "Sci-Fi|Crime", "J. Isaac|C. Murphy", "16+"),
    ("Glass City", 2022, "Drama|Romance", "E. Blunt|T. Holland", "13+"),
    ("Broken Frame", 2019, "Crime|Thriller", "R. Pattinson|A. de Armas", "16+"),
]


with open(DATA_DIR / "users.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["user"])
    for u in users:
        writer.writerow([u])


with open(DATA_DIR / "titles.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["title", "year", "genres", "cast", "maturity"])
    for t in titles:
        writer.writerow(t)

# --- WATCHES CSV (2000–2500 records) ---
random.seed(42)
rows = []
for _ in range(random.randint(2000, 2500)):
    user = random.choice(users)
    title = random.choice(titles)[0]
    rating = random.randint(2, 5)
    rows.append((user, title, rating))

with open(DATA_DIR / "watches.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["user", "title", "rating"])
    writer.writerows(rows)

print(f"✅ Dataset generated successfully at {DATA_DIR.resolve()}")
print(f"  - Users: {len(users)}")
print(f"  - Titles: {len(titles)}")
print(f"  - Watch records: {len(rows)}")