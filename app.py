import streamlit as st
from detector import train, classify
from eml_inspector import inspect_email

st.set_page_config(page_title="AI Phishing Detector", page_icon="🛡️", layout="wide")
st.markdown("**SOC Toolkit** · [Incident Operations](https://cyber-incident-management-api-rbkq.onrender.com/) · [Log analyzer](https://arima120-security-log-analyzer.streamlit.app/) · [Portfolio](https://github.com/arima120)")
st.title("AI Phishing Detector 2.0")
st.caption("Spanish email classification • TF-IDF + logistic regression")
st.warning("Educational prototype. Use synthetic messages only. Never rely on this tool alone for security decisions.")

import json
from pathlib import Path


@st.cache_resource
def load_json_model_v2(raw):
    return json.loads(raw)


model = load_json_model_v2(Path(__file__).with_name("model.json").read_text(encoding="utf-8"))
metrics = model["metrics"]
a, b, c, d = st.tabs(["Message analysis", "Model evaluation", "Methodology", "Email file investigation"])

with a:
    subject = st.text_input("Subject", "Aviso de seguridad")
    body = st.text_area("Email body", "Verifique su cuenta para evitar el bloqueo.", height=180)
    if st.button("Analyze message", type="primary"):
        if not (subject + body).strip():
            st.error("Enter a message.")
        else:
            result = classify(model, subject + " " + body)
            if not result["matched_features"]:
                st.warning("No known features; prediction is not informative.")
            st.metric("Prediction", result["label"].title())
            st.metric("Uncalibrated phishing score", f"{result['phishing_score']:.1%}")
            st.progress(result["phishing_score"])
            st.caption("Model score, not a verified probability of an attack.")

with b:
    report = metrics["report"]
    cols = st.columns(4)
    for col, (label, value) in zip(cols, [("Accuracy", report["accuracy"]), ("Precision", report["1"]["precision"]), ("Recall", report["1"]["recall"]), ("F1", report["1"]["f1-score"])]):
        col.metric(label, f"{value:.2%}")
    st.write("Confusion matrix — rows: actual; columns: predicted (legitimate, phishing)")
    st.table(metrics["matrix"])
    st.write("Cross-validation F1 (training only)")
    st.bar_chart(metrics["cv"])
    st.caption(f"Training: {metrics['train']} • Held-out test: {metrics['test']}")

with c:
    st.markdown("SpaPhish corpus: https://doi.org/10.17632/hz2d6gz7pc.5\n\nSubject and body only; normalized duplicate removal; stratified 80/20 split; five-fold cross-validation on training data. No external or English validation. Related campaigns may occur across partitions. Scores are not calibrated.")

with d:
    st.subheader("Inspect an email file")
    st.caption("Offline inspection only. Links and attachments are never opened or executed.")
    uploaded = st.file_uploader("Synthetic email (.eml)", type=["eml"])
    if uploaded:
        if uploaded.size > 2_000_000:
            st.error("Maximum file size: 2 MB.")
        else:
            try:
                email_data = inspect_email(uploaded.getvalue())
                st.write({"From": email_data["from"], "Reply-To": email_data["reply_to"], "Subject": email_data["subject"], "Date": email_data["date"]})
                if email_data["sender_reply_mismatch"]:
                    st.warning("From and Reply-To domains differ. Review the context.")
                st.caption("Header claims are not independently authenticated.")
                st.text(email_data["authentication_results"])
                st.subheader("Extracted URLs")
                st.dataframe([{"URL (not visited)": item["url"], "Host": item["host"]} for item in email_data["urls"]], hide_index=True)
                st.subheader("Attachments (metadata only)")
                st.dataframe([{"Filename": item["filename"], "Type": item["type"]} for item in email_data["attachments"]], hide_index=True)
                st.text_area("Extracted body (not rendered)", email_data["body"][:20000], height=180, disabled=True)
                if (email_data["subject"] + email_data["body"]).strip():
                    result = classify(model, email_data["subject"] + " " + email_data["body"][:20000])
                    st.metric("Text model prediction", result["label"].title())
                    st.metric("Uncalibrated phishing score", f"{result['phishing_score']:.1%}")
                    if not result["matched_features"]:
                        st.warning("No known features; prediction is not informative.")
                st.caption("Header and URL observations are separate from the text classifier. HTML-only messages may contain markup; no reputation or DNS checks are performed.")
            except (ValueError, TypeError, LookupError, UnicodeError):
                st.error("Unable to parse this email file.")
