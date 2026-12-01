import streamlit as st


def apply_theme():
    """Apply the shared FoodWise AI colour theme to a Streamlit page."""

    st.markdown("""
    <style>
    :root {
        --burgundy: #800020;
        --light-pink: #FADADD;
        --black: #171717;
        --sky-blue: #87CEEB;
        --grape-wine: #5B214B;
        --white: #FFFFFF;
    }

    /* Main page */
    .stApp,
    [data-testid="stMain"] {
        background-color: var(--light-pink);
        color: var(--black);
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: var(--burgundy);
    }
    [data-testid="stSidebar"] * {
        color: var(--white) !important;
    }

    /* Headings and text */
    h1, h2, h3, h4 {
        color: var(--burgundy) !important;
    }
    p, label, .stMarkdown, [data-testid="stCaptionContainer"] {
        color: var(--black);
    }

    /* Buttons */
    .stButton > button,
    .stFormSubmitButton > button {
        background-color: var(--burgundy) !important;
        color: var(--white) !important;
        border: 2px solid var(--grape-wine) !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
    }
    .stButton > button:hover,
    .stFormSubmitButton > button:hover {
        background-color: var(--grape-wine) !important;
        color: var(--white) !important;
        border-color: var(--sky-blue) !important;
    }

    /* Input controls */
    .stTextInput input,
    .stNumberInput input,
    .stDateInput input,
    .stTimeInput input,
    .stTextArea textarea {
        background-color: var(--white) !important;
        color: var(--black) !important;
        border: 1px solid var(--burgundy) !important;
        border-radius: 8px !important;
    }

    /* Dropdowns */
    [data-baseweb="select"] > div {
        background-color: var(--white);
        border-color: var(--burgundy);
    }

    /* Cards and metrics */
    [data-testid="stVerticalBlockBorderWrapper"],
    [data-testid="stMetric"],
    [data-testid="stForm"],
    [data-testid="stExpander"] {
        background-color: var(--white);
        border: 1px solid var(--sky-blue);
        border-radius: 12px;
    }
    [data-testid="stMetric"] {
        padding: 15px;
    }
    [data-testid="stMetricLabel"] {
        color: var(--grape-wine) !important;
    }
    [data-testid="stMetricValue"] {
        color: var(--burgundy) !important;
    }

    /* Tabs and selected accents */
    .stTabs [data-baseweb="tab"] {
        color: var(--grape-wine);
