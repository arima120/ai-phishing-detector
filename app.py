import streamlit as st
from detector import train, classify
st.set_page_config(page_title='AI Phishing Detector',page_icon='🛡️',layout='wide')
st.markdown("**SOC Toolkit** · [Incident Operations](https://cyber-incident-management-api-rbkq.onrender.com/) · [Log analyzer](https://arima120-security-log-analyzer.streamlit.app/) · [Portfolio](https://github.com/arima120)")
st.title('AI Phishing Detector 2.0')
st.caption('Spanish email classification • TF-IDF + logistic regression')
st.warning('Educational prototype. Use synthetic messages only. Never rely on this tool alone for security decisions.')
import json
from pathlib import Path

@st.cache_resource
def load_json_model_v2(raw):
    return json.loads(raw)

model = load_json_model_v2(Path(__file__).with_name('model.json').read_text(encoding='utf-8'))
metrics = model['metrics']
a,b,c=st.tabs(['Message analysis','Model evaluation','Methodology'])
with a:
    subject=st.text_input('Subject','Aviso de seguridad')
    body=st.text_area('Email body','Verifique su cuenta para evitar el bloqueo.',height=180)
    if st.button('Analyze message',type='primary'):
        if not (subject+body).strip(): st.error('Enter a message.')
        else:
            r=classify(model,subject+' '+body)
            if not r['matched_features']: st.warning('No known features; prediction is not informative.')
            st.metric('Prediction',r['label'].title());st.metric('Uncalibrated phishing score',f"{r['phishing_score']:.1%}")
            st.progress(r['phishing_score']);st.caption('Model score, not a verified probability of an attack.')
with b:
    report=metrics['report']; cols=st.columns(4)
    for col,(label,value) in zip(cols,[('Accuracy',report['accuracy']),('Precision',report['1']['precision']),('Recall',report['1']['recall']),('F1',report['1']['f1-score'])]): col.metric(label,f'{value:.2%}')
    st.write('Confusion matrix — rows: actual; columns: predicted (legitimate, phishing)');st.table(metrics['matrix'])
    st.write('Cross-validation F1 (training only)');st.bar_chart(metrics['cv'])
    st.caption(f"Training: {metrics['train']} • Held-out test: {metrics['test']}")
with c:
    st.markdown('SpaPhish corpus: https://doi.org/10.17632/hz2d6gz7pc.5\n\nSubject and body only; normalized duplicate removal; stratified 80/20 split; five-fold cross-validation on training data. No external or English validation. Related campaigns may occur across partitions. Scores are not calibrated.')
