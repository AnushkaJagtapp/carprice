import streamlit as st
from train_model import predict_price

st.set_page_config(page_title="Car Price Predictor", page_icon="🚗", layout="centered")

st.markdown(
    """
    <style>
    html, body {
        min-height: 100%;
        margin: 0;
        padding: 0;
        background:
            radial-gradient(circle at 20% 20%, rgba(255, 210, 240, 0.75), transparent 26%),
            radial-gradient(circle at 80% 10%, rgba(168, 230, 255, 0.75), transparent 30%),
            linear-gradient(135deg, #fffafc 0%, #f6f0ff 38%, #edf9ff 100%) !important;
        font-family: "Segoe UI", Tahoma, Geneva, Verdana, sans-serif;
    }
    [data-testid="stAppViewContainer"] {
        background: transparent !important;
    }
    .block-container {
        padding-top: 2rem !important;
        padding-bottom: 2rem !important;
        max-width: 1200px !important;
    }
    .page-shell {
        position: relative;
        padding: 1.25rem 0 1rem;
    }
    .page-shell::before,
    .page-shell::after {
        content: "";
        position: absolute;
        border-radius: 50%;
        filter: blur(40px);
        opacity: 0.72;
        z-index: 0;
    }
    .page-shell::before {
        width: 220px;
        height: 220px;
        background: rgba(255, 186, 232, 0.55);
        top: -20px;
        right: 8%;
    }
    .page-shell::after {
        width: 260px;
        height: 260px;
        background: rgba(166, 222, 255, 0.55);
        bottom: 5%;
        left: 3%;
    }
    .hero-panel {
        position: relative;
        z-index: 1;
        text-align: center;
        margin: 0 auto 1.5rem;
        max-width: 900px;
        padding: 2rem 2.2rem 1.4rem;
        border-radius: 32px;
        background: rgba(239, 234, 245, 0.82);
        border: 1px solid rgba(188, 157, 255, 0.28);
        box-shadow: 0 28px 80px rgba(125, 92, 170, 0.14);
        backdrop-filter: blur(18px);
    }
    .hero-badge {
        display: inline-block;
        padding: 0.4rem 0.9rem;
        border-radius: 999px;
        background: linear-gradient(135deg, rgba(244, 200, 255, 0.85), rgba(209, 241, 255, 0.9));
        color: #4e3d6f;
        font-size: 0.76rem;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        font-weight: 700;
        margin-bottom: 0.8rem;
    }
    .hero-panel h1 {
        margin: 0.2rem 0 0.6rem;
        color: #3a2752;
        font-size: clamp(2.2rem, 4vw, 4rem);
        line-height: 1.05;
        font-weight: 800;
        letter-spacing: -0.05em;
    }
    .hero-panel h1 span {
        background: linear-gradient(135deg, #8b5cf6 0%, #f472b6 50%, #38bdf8 100%);
        -webkit-background-clip: text;
        background-clip: text;
        color: transparent;
    }
    .hero-panel p {
        color: #5d5474;
        font-size: 1.06rem;
        max-width: 700px;
        margin: 0 auto;
        line-height: 1.7;
    }
    .chip-row {
        display: flex;
        flex-wrap: wrap;
        justify-content: center;
        gap: 0.5rem;
        margin-top: 1rem;
    }
    .chip {
        display: inline-flex;
        align-items: center;
        gap: 0.4rem;
        padding: 0.5rem 0.8rem;
        border-radius: 999px;
        background: rgba(255,255,255,0.7);
        border: 1px solid rgba(173, 146, 228, 0.2);
        color: #564a73;
        font-size: 0.8rem;
        font-weight: 600;
    }
    .css-18e3th9,
    .css-1d391kg,
    .css-1v0mbdj,
    .css-1adrfps {
        background: rgba(232, 227, 236, 0.9) !important;
        box-shadow: 0 18px 60px rgba(134, 112, 184, 0.12) !important;
        border-radius: 30px !important;
        padding: 1.4rem 1.4rem !important;
        border: 1px solid rgba(199, 183, 248, 0.42) !important;
        backdrop-filter: blur(16px) !important;
    }
    div.stButton > button {
        background: linear-gradient(135deg, #f7b7ff 0%, #9fe7ff 100%) !important;
        color: #2e2344 !important;
        border: none !important;
        padding: 0.9rem 1.5rem !important;
        font-weight: 800 !important;
        letter-spacing: 0.01em;
        transition: transform 0.2s ease, box-shadow 0.2s ease !important;
        box-shadow: 0 15px 36px rgba(150, 118, 214, 0.25) !important;
        border-radius: 18px !important;
    }
    div.stButton > button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 18px 42px rgba(150, 118, 214, 0.3) !important;
    }
    .result-card {
        background: linear-gradient(180deg, rgba(239,236,244,0.95), rgba(245,242,250,0.94)) !important;
        border: 1px solid rgba(214, 198, 255, 0.7) !important;
        border-radius: 28px !important;
        padding: 1.7rem !important;
        margin-top: 1rem !important;
        color: #3f3f60 !important;
        box-shadow: 0 18px 45px rgba(122, 100, 180, 0.08);
    }
    .result-card h3 {
        margin-bottom: 0.5rem !important;
        color: #6d46b0 !important;
        font-size: 1.25rem !important;
    }
    .stTextInput>div>div>input,
    .stSelectbox>div>div>div>label,
    .stSlider>div>div>div>div {
        color: #4f3f64 !important;
    }
    .main .block-container {
        background: transparent !important;
    }
    .stSlider [data-testid="stBaseSlider"] {
        border-radius: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class='page-shell'>
        <div class='hero-panel'>
            <div class='hero-badge'>Car insights</div>
            <h1>Price your next <span>dream ride</span></h1>
            <p>Explore a more personal way to estimate your car’s value with thoughtful details, confident numbers, and a polished experience built for quick decisions.</p>
            <div class='chip-row'>
                <div class='chip'>🚘 Smart estimate</div>
                <div class='chip'>📍 Detailed inputs</div>
                <div class='chip'>💸 Real-time pricing</div>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

company_options = [
    "Toyota",
    "Honda",
    "Ford",
    "Maruti",
    "Hyundai",
    "BMW",
    "Tata",
    "Kia",
    "Renault",
    "Volkswagen",
]

fuel_options = ["Petrol", "Diesel", "CNG", "Electric"]
transmission_options = ["Manual", "Automatic"]
owner_options = ["First Owner", "Second Owner", "Third Owner", "Fourth Owner and Above"]
body_type_options = ["Hatchback", "Sedan", "SUV", "MPV", "Luxury"]

left_col, right_col = st.columns([2, 1])

with st.form("prediction_form"):
    st.markdown(
        """
        <div class='result-card'>
            <h3>Tell us about the car</h3>
            <p style='color:#4b4b6d; margin:0;'>Fill in the details below and we’ll turn the numbers into a sharp price estimate.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    company = st.selectbox("Company", company_options, index=0)
    year = st.slider("Year of manufacture", min_value=1990, max_value=2035, value=2018, step=1)
    kms_driven = st.slider("Kilometers driven", min_value=0, max_value=500000, value=25000, step=500)
    fuel_type = st.selectbox("Fuel type", fuel_options, index=0)
    transmission = st.selectbox("Transmission", transmission_options, index=0)
    owner_type = st.selectbox("Owner type", owner_options, index=0)
    body_type = st.selectbox("Body type", body_type_options, index=2)
    mileage = st.slider("Mileage (km/l)", min_value=5.0, max_value=30.0, value=18.0, step=0.5)
    engine = st.slider("Engine (cc)", min_value=800, max_value=5000, value=1800, step=100)
    seats = st.slider("Number of seats", min_value=2, max_value=9, value=5, step=1)

    submitted = st.form_submit_button("Predict Price")

if submitted:
    features = {
        "company": company,
        "year": int(year),
        "kms_driven": int(kms_driven),
        "fuel_type": fuel_type,
        "transmission": transmission,
        "owner_type": owner_type,
        "body_type": body_type,
        "mileage": float(mileage),
        "engine": int(engine),
        "seats": int(seats),
    }

    price = predict_price(features)
    st.markdown(
        f"""
        <div class='result-card'>
            <h3>Estimated car price</h3>
            <p style='font-size:2.7rem; font-weight:700; margin:0.25rem 0; color:#f59e0b;'>₹{price:,.0f}</p>
            <p style='color:#cbd5e1;'>Based on the selected car details, this is the model's predicted selling price.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
