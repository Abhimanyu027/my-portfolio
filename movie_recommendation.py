import streamlit as st
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# --- 1. MOCK DATA & MODEL SETUP ---
# Caching this so we don't recalculate the math every time you click a button
@st.cache_data
def load_data_and_model():
    # A small dummy dataset of movies and their genres/keywords
    data = {
        'title': [
            'The Matrix', 'Inception', 'Interstellar', 'The Notebook', 
            'Titanic', 'The Hangover', 'Superbad', 'The Avengers', 
            'Iron Man', 'The Vow', 'Dune', 'Step Brothers'
        ],
        'tags': [
            'Action Sci-Fi Hacker Dystopia', 
            'Action Sci-Fi Thriller Dream', 
            'Sci-Fi Drama Space Time-travel', 
            'Romance Drama Love', 
            'Romance Drama Boat Historical', 
            'Comedy Crazy Vegas', 
            'Comedy Teen Highschool', 
            'Action Sci-Fi Superhero Marvel', 
            'Action Sci-Fi Superhero Marvel', 
            'Romance Drama Memory',
            'Sci-Fi Desert Epic Space',
            'Comedy Step-family Crazy'
        ]
    }
    df = pd.DataFrame(data)

    # Convert the text 'tags' into numerical vectors
    tfidf = TfidfVectorizer(stop_words='english')
    tfidf_matrix = tfidf.fit_transform(df['tags'])

    # Calculate the similarity score between every movie and every other movie
    cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)
    
    return df, cosine_sim

df, cosine_sim = load_data_and_model()

# --- 2. RECOMMENDATION LOGIC ---
def get_recommendations(movie_title):
    # Find the index of the movie the user selected
    idx = df.index[df['title'] == movie_title].tolist()[0]
    
    # Get similarity scores for all movies compared to the selected one
    sim_scores = list(enumerate(cosine_sim[idx]))
    
    # Sort the movies based on the similarity scores (highest to lowest)
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)
    
    # Get the top 3 most similar movies (ignoring the 1st one, which is the movie itself)
    top_movie_indices = [i[0] for i in sim_scores[1:4]]
    
    # Return the titles and their matching tags
    return df.iloc[top_movie_indices]

# --- 3. STREAMLIT USER INTERFACE ---
st.set_page_config(page_title="Movie Recommender", page_icon="🍿")

st.title("🍿 Movie Recommendation System")
st.write("Select a movie you love, and we'll recommend 3 similar ones based on their genres and keywords!")

st.markdown("---")

# User Selection Dropdown
selected_movie = st.selectbox(
    "Search for a movie:",
    df['title'].values
)

st.markdown("---")

# Prediction Button
if st.button("Recommend Movies", type="primary"):
    with st.spinner('Finding the best matches...'):
        recommendations = get_recommendations(selected_movie)
        
        st.success(f"### Because you liked **{selected_movie}**, you might enjoy:")
        
        # Display recommendations in a clean format
        for index, row in recommendations.iterrows():
            st.markdown(f"🎬 **{row['title']}**")
            st.caption(f"*Tags: {row['tags']}*")
            st.write("") # Blank space