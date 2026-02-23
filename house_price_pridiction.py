import streamlit as st
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder

# --- 1. MOCK DATA & MODEL TRAINING ---
# We use @st.cache_resource so the model only trains once when the app starts
@st.cache_resource
def load_model():
    # Creating a dummy dataset
    data = {
        'rooms': [1, 2, 3, 4, 2, 3, 4, 5, 1, 3, 4, 2],
        'sqft': [500, 800, 1200, 1500, 900, 1100, 1800, 2500, 600, 1300, 2000, 850],
        'locality': ['Rural', 'Suburb', 'Downtown', 'Downtown', 'Rural', 'Suburb', 'Suburb', 'Downtown', 'Rural', 'Downtown', 'Downtown', 'Suburb'],
        'price': [50000, 120000, 250000, 320000, 80000, 180000, 280000, 500000, 55000, 260000, 400000, 125000]
    }
    df = pd.DataFrame(data)

    # Machine Learning models need numbers, so we encode the text 'locality' into numbers
    le = LabelEncoder()
    df['locality_encoded'] = le.fit_transform(df['locality'])

    # Define our features (X) and target (y)
    X = df[['rooms', 'sqft', 'locality_encoded']]
    y = df['price']

    # Train a simple Random Forest model
    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(X, y)

    return model, le

# Load the model and the label encoder
model, label_encoder = load_model()

# --- 2. STREAMLIT USER INTERFACE ---
st.set_page_config(page_title="House Price Predictor", page_icon="🏡")

st.title("🏡 House Price Prediction App")
st.write("Enter the details of the house below to estimate its market price.")

st.markdown("---")

# User Inputs
col1, col2 = st.columns(2)

with col1:
    # 1. Number of rooms
    rooms = st.selectbox("Number of Rooms", options=[1, 2, 3, 4, 5, 6, 7, 8])
    
    # 3. Locality
    locality = st.selectbox("Locality", options=['Downtown', 'Suburb', 'Rural'])

with col2:
    # 2. Sqft area
    sqft = st.number_input("Square Footage (sqft)", min_value=300, max_value=10000, value=1200, step=100)

st.markdown("---")

# --- 3. PREDICTION LOGIC ---
if st.button("Predict Price", type="primary"):
    # Convert the user's locality text back into the number the model understands
    loc_encoded = label_encoder.transform([locality])[0]
    
    # Format the input exactly how the model was trained
    input_features = np.array([[rooms, sqft, loc_encoded]])
    
    # Make the prediction
    predicted_price = model.predict(input_features)[0]
    
    # Display the result
    st.success(f"### Estimated Price: ${predicted_price:,.2f}")
    
    st.info("💡 *Note: This prediction is based on a dummy dataset for demonstration purposes.*")