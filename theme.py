import streamlit as st


def apply_theme():
    """Apply FoodWise AI colours with readable text contrast."""

    st.markdown(
        """
        <style>
        /* Main page: very light pink background with dark readable text */
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"] {
            background-color: #FFF7F8;
            color: #171717;
        }

        /* Main page text */
        [data-testid="stMain"] p,
        [data-testid="stMain"] label,
        [data-testid="stMain"] span,
        [data-testid="stMain"] li,
        [data-testid="stMain"] div {
            color: #171717;
        }

        /* Keep headings in burgundy */
        [data-testid="stMain"] h1,
        [data-testid="stMain"] h2,
        [data-testid="stMain"] h3,
        [data-testid="stMain"] h4 {
            color: #800020;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background-color: #800020;
        }

        [data-testid="stSidebar"] * {
            color: #FFFFFF;
        }

        /* Buttons */
        .stButton > button,
        [data-testid="stFormSubmitButton"] button {
            background-color: #800020;
            color: #FFFFFF !important;
            border: 1px solid #800020;
            border-radius: 8px;
        }

        .stButton > button p,
        [data-testid="stFormSubmitButton"] button p {
            color: #FFFFFF !important;
        }

        .stButton > button:hover,
        [data-testid="stFormSubmitButton"] button:hover {
            background-color: #5B214B;
            border-color: #5B214B;
        }

        /* White cards and metric panels */
        [data-testid="stMetric"],
        [data-testid="stExpander"],
        [data-testid="stVerticalBlockBorderWrapper"] {
            background-color: #FFFFFF;
            border-radius: 10px;
        }

        [data-testid="stMetric"] label,
        [data-testid="stMetric"] [data-testid="stMetricValue"],
        [data-testid="stMetric"] [data-testid="stMetricDelta"] {
            color: #171717 !important;
        }

        /* Form fields */
        input, textarea,
        [data-baseweb="select"] > div {
            background-color: #FFFFFF !important;
            color: #171717 !important;
        }

        input::placeholder,
        textarea::placeholder {
            color: #666666 !important;
        }

        /* Dataframes and tables */
        [data-testid="stDataFrame"],
        [data-testid="stTable"] {
            background-color: #FFFFFF;
        }

        /* Alerts */
        [data-testid="stAlert"] {
            border-radius: 8px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def show_brand():
    """Display the FoodWise AI heading."""

    st.markdown(
        """
        <div style="
            background-color: #800020;
            padding: 18px;
            border-radius: 12px;
            text-align: center;
            margin-bottom: 18px;
        ">
            <h1 style="color: #FFFFFF; margin: 0;">FoodWise AI</h1>
            <p style="color: #FADADD; margin: 5px 0 0 0;">
                Intelligent Canteen Management System
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
