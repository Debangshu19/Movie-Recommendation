import streamlit as st
import pickle
import pandas as pd
import requests
import time
import os
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("API_KEY")

session = requests.Session()  # TCP connection reuse

def fetch_movie_details(movie_id):
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}&language=en-US"
        #headers = {"User-Agent": "Mozilla/5.0"}

        response = session.get(url)
        data = response.json()

        poster_path = data.get("poster_path")
        rating = data.get("vote_average")

        poster_url = "https://image.tmdb.org/t/p/w500/" + poster_path

        return poster_url, rating

    except Exception as e:
        print("Connection Error:", e)
        return "",""

st.title("Movie Recommender System")

movies_dict = pickle.load(open('movie_dict.pkl', 'rb'))
movies = pd.DataFrame(movies_dict)

selected_movie_name = st.selectbox("Select your Movie", movies['title'].values)

similarity = pickle.load(open('similarity.pkl', 'rb'))


def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]

    movies_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommend_movies = []
    recommended_movies_posters = []
    recommended_movies_ratings = []

    for i in movies_list:
        movie_id = movies[movies['title'] == movies.iloc[i[0]].title]['movie_id'].values[0]

        poster, rating = fetch_movie_details(movie_id)

        if poster != "":
            recommend_movies.append(movies.iloc[i[0]].title)
            recommended_movies_posters.append(poster)
        if rating != "":
            recommended_movies_ratings.append(rating)

        time.sleep(1)

    return recommend_movies, recommended_movies_posters, recommended_movies_ratings


if st.button('Recommend'):

    names, posters, ratings = recommend(selected_movie_name)

    cols = st.columns(5)
    size = len(posters)

    for i in range(0,size):
        with cols[i]:
            st.text(names[i])
            st.image(posters[i])
            st.text(f"⭐ {ratings[i]}")