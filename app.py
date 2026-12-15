import streamlit as st
from detector import train, classify

st.set_page_config(page_title="AI Phishing Detector", page_icon="✉️")
st.title("AI Phishing Detector")
st.warning("Educational prototype trained on 12 synthetic examples. Not a reliable security filter.")
@st.cache_resource
def get_model():
    return train()

message = st.text_area("Message to classify", "urgent verify your account password now")
if st.button("Analyze message"):
    if not message.strip():
        st.error("Enter a message.")
    else:
        result = classify(get_model(), message)
        st.metric("Model prediction", result["label"].title())
        st.metric("Uncalibrated phishing model score", f"{result['phishing_score']:.3f}")
        st.caption("TF-IDF → Logistic regression. No independent validation.")
