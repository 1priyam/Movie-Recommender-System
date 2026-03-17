
import pickle
import os

import pandas as pd
import requests
import streamlit as st

PLACEHOLDER_POSTER = "placeholder_poster.svg"
TMDB_API_KEY = os.getenv("TMDB_API_KEY", "12c7e70538423f52a70e4ac7d661405a")
TMDB_IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"


def build_image_url(image_path):
    if image_path:
        return f"{TMDB_IMAGE_BASE_URL}{image_path}"
    return None


def fetch_json(url, params=None):
    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        return None


def fetch_poster(movie_id, movie_title):
    movie_data = fetch_json(
        f"https://api.themoviedb.org/3/movie/{movie_id}",
        params={"api_key": TMDB_API_KEY, "language": "en-US"},
    )
    if movie_data:
        image_url = build_image_url(movie_data.get("poster_path")) or build_image_url(movie_data.get("backdrop_path"))
        if image_url:
            return image_url

    search_data = fetch_json(
        "https://api.themoviedb.org/3/search/movie",
        params={"api_key": TMDB_API_KEY, "language": "en-US", "query": movie_title},
    )
    if search_data:
        for result in search_data.get("results", []):
            image_url = build_image_url(result.get("poster_path")) or build_image_url(result.get("backdrop_path"))
            if image_url:
                return image_url

    return PLACEHOLDER_POSTER


def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]
    movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]

    recommended_movies = []
    recommended_movies_posters = []
    for i in movies_list:
        movie_id = movies.iloc[i[0]].movie_id
        movie_title = movies.iloc[i[0]].title
        recommended_movies.append(movie_title)
        recommended_movies_posters.append(fetch_poster(movie_id, movie_title))
    return recommended_movies, recommended_movies_posters


movies_dict = pickle.load(open('movie_dict.pkl', 'rb'))
movies = pd.DataFrame(movies_dict)

similarity = pickle.load(open('similarity.pkl', 'rb'))

st.title('Movie Recommender System')

selected_movie_name = st.selectbox(
    'Select a movie',
    movies['title'].values
)

if st.button('Recommend'):
    names, posters = recommend(selected_movie_name)

    col1, col2, col3, col4, col5 = st.columns(5)
    with col1:
        st.text(names[0])
        st.image(posters[0])

    with col2:
        st.text(names[1])
        st.image(posters[1])

    with col3:
        st.text(names[2])
        st.image(posters[2])

    with col4:
        st.text(names[3])
        st.image(posters[3])

    with col5:
        st.text(names[4])
        st.image(posters[4])
