# DS-GraphMovieRecommender

A feature-rich **Movie Recommendation System** built using **Python** and **Tkinter**. This application utilizes graph theory and content-based filtering to analyze relationships between genres, actors, and directors, running on the "500 Best Movies IMDb" dataset.

## Features

* 🕸️ **Graph-Based Logic** – Movies are treated as nodes in a network; connections are formed based on shared attributes (Cast, Director, Genre) rather than simple user ratings.
* ⚡ **Weighted Similarity Algorithms** – A custom scoring system prioritizes specific connections: Genres (3x weight), Actors (2x weight), and Directors (1x weight) for nuanced suggestions.
* 📥 **Auto-Dataset Fetching** – Automatically downloads the latest data directly from Kaggle using `kagglehub` upon the first launch.
* 🎨 **Interactive Dark UI** – A clean, "Dark Mode" graphical interface built with Tkinter, featuring scrollable results, poster support, and color-coded logs.
* 🔍 **Multi-Input Support** – Accepts single titles or comma-separated lists (e.g., "Pulp Fiction, Gladiator") to find the perfect blend of multiple movie styles.

## Dataset

This project automatically fetches data from the following Kaggle source:
* **Dataset:** [The 500 Best Movies IMDb](https://www.kaggle.com/datasets/moazeldsokyx/the-500-best-movies-imdb)
* **Format:** CSV (Automatically parsed and cleaned by the application).

## How to Run

1. **Install Dependencies:** Ensure Python is installed, then run the following command to get the required libraries:
   ```bash
   pip install pandas kagglehub pillow
