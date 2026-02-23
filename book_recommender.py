import streamlit as st
import pandas as pd
import random

# --- 1. MOCK DATASET ---
@st.cache_data
def load_books():
    # Creating a dummy database of books with specific attributes
    data = {
        'Title': [
            'Project Hail Mary', 'The Martian', 'Dune', '1984',
            'Mistborn', 'The Hobbit', 'A Game of Thrones', 'The Color of Magic',
            'Gone Girl', 'The Girl with the Dragon Tattoo', 'Sherlock Holmes',
            'Atomic Habits', 'Sapiens', 'Thinking, Fast and Slow',
            'Pride and Prejudice', 'The Notebook', 'Red, White & Royal Blue'
        ],
        'Author': [
            'Andy Weir', 'Andy Weir', 'Frank Herbert', 'George Orwell',
            'Brandon Sanderson', 'J.R.R. Tolkien', 'George R.R. Martin', 'Terry Pratchett',
            'Gillian Flynn', 'Stieg Larsson', 'Arthur Conan Doyle',
            'James Clear', 'Yuval Noah Harari', 'Daniel Kahneman',
            'Jane Austen', 'Nicholas Sparks', 'Casey McQuiston'
        ],
        'Genre': [
            'Sci-Fi', 'Sci-Fi', 'Sci-Fi', 'Sci-Fi',
            'Fantasy', 'Fantasy', 'Fantasy', 'Fantasy',
            'Mystery', 'Mystery', 'Mystery',
            'Non-Fiction', 'Non-Fiction', 'Non-Fiction',
            'Romance', 'Romance', 'Romance'
        ],
        'Length': [
            'Medium', 'Medium', 'Epic', 'Medium',
            'Epic', 'Medium', 'Epic', 'Quick Read',
            'Medium', 'Epic', 'Quick Read',
            'Quick Read', 'Epic', 'Epic',
            'Medium', 'Quick Read', 'Medium'
        ],
        'Vibe': [
            'Inspiring', 'Action-Packed', 'Dark/Gritty', 'Dark/Gritty',
            'Action-Packed', 'Lighthearted', 'Dark/Gritty', 'Lighthearted',
            'Dark/Gritty', 'Dark/Gritty', 'Thought-Provoking',
            'Inspiring', 'Thought-Provoking', 'Thought-Provoking',
            'Lighthearted', 'Inspiring', 'Lighthearted'
        ],
        'Description': [
            "An astronaut wakes up alone on a spaceship and must save Earth.",
            "An astronaut is stranded on Mars and has to science his way to survival.",
            "A complex political and ecological epic set on a desert planet.",
            "A chilling dystopian novel about a totalitarian regime.",
            "A thief discovers he has magical powers and plots to overthrow an empire.",
            "A reluctant hobbit goes on an adventure to steal treasure from a dragon.",
            "Noble families vie for control of the Iron Throne.",
            "A hilarious, satirical take on classic fantasy tropes.",
            "A woman disappears on her anniversary, and her husband is the prime suspect.",
            "A disgraced journalist and a hacker investigate a decades-old disappearance.",
            "Classic detective tales of deduction and logic.",
            "A practical guide on how to build good habits and break bad ones.",
            "A brief history of humankind and how we came to dominate the earth.",
            "A deep dive into how our minds make decisions.",
            "A classic tale of love, reputation, and class in 19th-century England.",
            "A touching story of enduring love read from a faded notebook.",
            "A fun, modern romance between the First Son of the US and a Prince of Wales."
        ]
    }
    return pd.DataFrame(data)

df = load_books()

# --- 2. STREAMLIT UI ---
st.set_page_config(page_title="Book Matchmaker", page_icon="📚")

st.title("📚 Book Matchmaker")
st.write("Tell us what you're in the mood for, and we'll find your next great read!")
st.markdown("---")

# User Input Columns
col1, col2, col3 = st.columns(3)

with col1:
    selected_genre = st.selectbox("1. Pick a Genre", df['Genre'].unique())

with col2:
    selected_length = st.selectbox("2. How long?", ['Quick Read', 'Medium', 'Epic'])

with col3:
    selected_vibe = st.selectbox("3. What's the Vibe?", ['Action-Packed', 'Dark/Gritty', 'Inspiring', 'Lighthearted', 'Thought-Provoking'])

st.markdown("---")

# --- 3. FILTERING LOGIC ---
if st.button("Find My Next Read", type="primary"):
    with st.spinner("Searching the library..."):
        
        # Filter the dataset based on all 3 criteria
        filtered_df = df[
            (df['Genre'] == selected_genre) & 
            (df['Length'] == selected_length) & 
            (df['Vibe'] == selected_vibe)
        ]
        
        # Display the Results
        if not filtered_df.empty:
            st.success("### 🎉 We found a match for you!")
            
            # If there are multiple matches, pick a random one, or just show the first one
            book = filtered_df.sample(1).iloc[0]
            
            st.markdown(f"## 📖 {book['Title']}")
            st.markdown(f"**By:** {book['Author']}")
            st.write(f"*{book['Description']}*")
            
            # Fun little tags
            st.caption(f"🏷️ {book['Genre']} | ⏱️ {book['Length']} | ✨ {book['Vibe']}")
            
        else:
            # Fallback logic if the exact combination doesn't exist in our small database
            st.warning("We couldn't find an *exact* match for that specific combination in our database.")
            st.write("But based on your genre choice, how about this instead?")
            
            fallback_df = df[df['Genre'] == selected_genre]
            fallback_book = fallback_df.sample(1).iloc[0]
            
            st.markdown(f"## 📖 {fallback_book['Title']}")
            st.markdown(f"**By:** {fallback_book['Author']}")
            st.write(f"*{fallback_book['Description']}*")
            st.caption(f"🏷️ {fallback_book['Genre']} | ⏱️ {fallback_book['Length']} | ✨ {fallback_book['Vibe']}")