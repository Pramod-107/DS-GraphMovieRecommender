    import kagglehub
    import pandas as pd
    import tkinter as tk
    from tkinter import ttk, messagebox
    from PIL import Image, ImageTk
    import heapq
    import os

    print("Downloading dataset from KaggleHub...")
    dataset_path = kagglehub.dataset_download("moazeldsokyx/the-500-best-movies-imdb")
    print("Dataset downloaded to:", dataset_path)

    # Find the CSV file in the downloaded folder
    csv_file = None
    for file in os.listdir(dataset_path):
        if file.endswith(".csv"):
            csv_file = os.path.join(dataset_path, file)
            break

    if not csv_file:
        raise FileNotFoundError("❌ No CSV file found in the KaggleHub dataset folder!")

    print("Using CSV file:", csv_file)


    df = pd.read_csv(csv_file)

    # Normalize column names (lowercase and strip spaces)
    df.columns = df.columns.str.lower().str.strip()

    print("Columns in dataset:", df.columns.tolist())

    # Drop rows that are missing essential info
    required_cols = ["movie name", "genre", "directors", "stars"]
    df = df.dropna(subset=required_cols)

    print(f"Loaded {len(df)} movies after cleaning.")

    class MovieRecommendationSystem:
        def __init__(self):
            self.graph = {}
            self.movies = set()
            self.genre_map = {}
            self.actor_map = {}
            self.director_map = {}
            self.movie_lookup = {}

        def add_movie(self, title, genres, actors, director):
            clean_title = title.strip()
            lower_title = clean_title.lower()

            # Add to basic data structures
            self.movies.add(clean_title)
            self.movie_lookup[lower_title] = clean_title
            self.graph[clean_title] = []

            # Add to mapping dictionaries
            for g in genres:
                self.genre_map.setdefault(g, []).append(clean_title)
            for a in actors:
                self.actor_map.setdefault(a, []).append(clean_title)
            self.director_map.setdefault(director, []).append(clean_title)

        def build_graph(self):
            movie_list = list(self.movies)
            for i in range(len(movie_list)):
                for j in range(i + 1, len(movie_list)):
                    m1, m2 = movie_list[i], movie_list[j]
                    score = self.compute_similarity(m1, m2)
                    if score > 0:
                        self.graph[m1].append((m2, score))
                        self.graph[m2].append((m1, score))

        def compute_similarity(self, m1, m2):
            genres1 = [g for g, v in self.genre_map.items() if m1 in v]
            genres2 = [g for g, v in self.genre_map.items() if m2 in v]
            actors1 = [a for a, v in self.actor_map.items() if m1 in v]
            actors2 = [a for a, v in self.actor_map.items() if m2 in v]
            directors1 = [d for d, v in self.director_map.items() if m1 in v]
            directors2 = [d for d, v in self.director_map.items() if m2 in v]

            # Weighted overlap score
            score = (
                len(set(genres1) & set(genres2)) * 3 +
                len(set(actors1) & set(actors2)) * 2 +
                len(set(directors1) & set(directors2))
            )
            return score

        def recommend(self, movies, top_k=5):
            combined_scores = {}
            for movie in movies:
                if movie not in self.graph:
                    continue
                for neighbor, score in self.graph[movie]:
                    if neighbor not in movies:
                        combined_scores[neighbor] = combined_scores.get(neighbor, 0) + score

            top_movies = heapq.nlargest(top_k, combined_scores.items(), key=lambda x: x[1])
            return top_movies

    system = MovieRecommendationSystem()

    for _, row in df.iterrows():
        title = row["movie name"]
        genres = [g.strip() for g in str(row["genre"]).split(",")]
        actors = [a.strip() for a in str(row["stars"]).split(",")]
        director = str(row["directors"]).strip()
        system.add_movie(title, genres, actors, director)

    print("Building movie similarity graph (this may take a moment)...")
    system.build_graph()
    print("Graph built successfully with", len(system.movies), "movies.")

    class MovieApp:
        def __init__(self, root, system):
            self.system = system
            self.root = root
            self.root.title("Movie Recommendation System (Kaggle IMDb 500)")
            self.root.geometry("950x750")
            self.root.config(bg="#0f111a")

            main_frame = tk.Frame(root, bg="#0f111a")
            main_frame.pack(fill="both", expand=True)

            canvas = tk.Canvas(main_frame, bg="#0f111a", highlightthickness=0)
            scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
            self.scrollable_frame = tk.Frame(canvas, bg="#0f111a")

            self.scrollable_frame.bind(
                "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )

            canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")

            # Title
            tk.Label(
                self.scrollable_frame,
                text="Movie Recommendation System (IMDB Top 500)",
                font=("Helvetica", 22, "bold"),
                bg="#0f111a", fg="#00e6a8"
            ).pack(pady=15)

            # Movie list
            self.display_movie_list()

            # Display sample posters
            self.display_posters([
                "Pulp_Fiction.jpg",
                "Interstellar.jpg",
                "Godfather.jpg",
                "Dark_Knight.jpg"
            ])

            # Input field
            self.create_input_area()

            # Recommend button
            ttk.Button(
                self.scrollable_frame, text="Get Recommendations!",
                command=self.show_recommendations
            ).pack(pady=10)

            # Output area
            self.output_box = tk.Text(
                self.scrollable_frame, height=15, wrap="word", bg="#1c1f2b", fg="#ffffff",
                font=("Consolas", 11), relief="flat"
            )
            self.output_box.pack(fill="both", expand=True, padx=20, pady=10)
            self.root.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

        def display_movie_list(self):
            frame = tk.LabelFrame(
                self.scrollable_frame, text="Movies in Database",
                bg="#0f111a", fg="#ffffff", font=("Helvetica", 12, "bold")
            )
            frame.pack(fill="x", padx=20, pady=10)
            box = tk.Text(frame, height=6, wrap="word", bg="#1c1f2b", fg="#00e6ff",
                          font=("Consolas", 11), relief="flat")
            box.pack(fill="x", padx=10, pady=5)
            box.insert("1.0", ", ".join(sorted(list(self.system.movies))[:50]) + " ...")
            box.config(state="disabled")

        def display_posters(self, poster_files):
            frame = tk.Frame(self.scrollable_frame, bg="#0f111a")
            frame.pack(pady=10)

            for file in poster_files:
                path = os.path.join("img", file)

                if os.path.exists(path):
                    img = Image.open(path).resize((200, 280))
                    poster = ImageTk.PhotoImage(img)
                    lbl = tk.Label(frame, image=poster, bg="#0f111a")
                    lbl.image = poster
                    lbl.pack(side="left", padx=10)
                else:
                    tk.Label(
                        frame,
                        text=f"[Poster Missing: {os.path.basename(file)}]",
                        fg="#888", bg="#0f111a", font=("Consolas", 10)
                    ).pack(side="left", padx=20)

        def create_input_area(self):
            frame = tk.Frame(self.scrollable_frame, bg="#0f111a")
            frame.pack(pady=10)
            tk.Label(frame, text="Enter movie(s) (comma separated):",
                     bg="#0f111a", fg="#ffffff", font=("Helvetica", 12)).pack()
            self.input_entry = tk.Entry(frame, width=60, font=("Helvetica", 12))
            self.input_entry.pack(pady=5)

        def show_recommendations(self):
            user_input = self.input_entry.get().strip()
            if not user_input:
                messagebox.showinfo("Input Required", "Please enter at least one movie name.")
                return

            movies_entered = [m.strip().lower() for m in user_input.split(",") if m.strip()]
            valid_movies, invalid_movies = [], []

            for m in movies_entered:
                if m in self.system.movie_lookup:
                    valid_movies.append(self.system.movie_lookup[m])
                else:
                    invalid_movies.append(m)

            self.output_box.config(state="normal")
            self.output_box.delete("1.0", tk.END)

            if invalid_movies:
                self.output_box.insert(tk.END, "Not in database:\n", "error")
                for m in invalid_movies:
                    self.output_box.insert(tk.END, f"   {m}\n", "error")
                self.output_box.insert(tk.END, "\n")

            if valid_movies:
                recommendations = self.system.recommend(valid_movies)
                if recommendations:
                    self.output_box.insert(tk.END, f"Recommendations for {', '.join(valid_movies)}:\n", "title")
                    for rec, score in recommendations:
                        self.output_box.insert(tk.END, f"   → {rec} (Similarity Score: {score})\n", "score")
                    self.output_box.insert(tk.END, "\n")
                else:
                    self.output_box.insert(tk.END, "No recommendations found.\n\n", "info")

            if not valid_movies and invalid_movies:
                self.output_box.insert(tk.END, "No valid movies found for recommendation.\n", "info")

            # Style output
            self.output_box.tag_config("error", foreground="#ff4444", font=("Consolas", 11, "bold"))
            self.output_box.tag_config("title", foreground="#00e6ff", font=("Consolas", 11, "bold"))
            self.output_box.tag_config("score", foreground="#00ff88")
            self.output_box.tag_config("info", foreground="#aaaaaa")
            self.output_box.config(state="disabled")

    if __name__ == "__main__":
        root = tk.Tk()
        app = MovieApp(root, system)
        root.mainloop()
