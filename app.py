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
from email import policy
from email.parser import BytesParser
from email.utils import parseaddr
from urllib.parse import urlsplit
import re
a,b,c,d=st.tabs(['Message analysis','Model evaluation','Methodology','Email file investigation'])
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

with d:
    st.subheader('Inspect an email file')
    st.caption('Offline inspection only. Links and attachments are never opened or executed.')
    uploaded=st.file_uploader('Synthetic email (.eml)',type=['eml'])
    if uploaded:
        raw=uploaded.getvalue()
        if len(raw)>2_000_000:
            st.error('Maximum file size: 2 MB.')
        else:
            try:
                msg=BytesParser(policy=policy.default).parsebytes(raw)
                sender=str(msg.get('From',''))
                reply=str(msg.get('Reply-To',''))
                subject=str(msg.get('Subject',''))
                part=msg.get_body(preferencelist=('plain','html'))
                body=part.get_content() if part else ''
                if not isinstance(body,str): body=''
                st.write({'From':sender,'Reply-To':reply,'Subject':subject,'Date':str(msg.get('Date',''))})
                def domain(address):
                    return parseaddr(address)[1].rpartition('@')[2].lower()
                if domain(sender) and domain(reply) and domain(sender)!=domain(reply):
                    st.warning('From and Reply-To domains differ. Review the context.')
                st.caption('Header claims are not independently authenticated.')
                st.text(str(msg.get('Authentication-Results','Not supplied')))
                links=sorted(set(re.findall(r'https?://[^\s<>"\']+',body,re.I)))
                st.subheader('Extracted URLs')
                rows=[]
                for link in links[:100]:
                    try:
                        host=urlsplit(link).hostname or ''
                    except ValueError:
                        host='Invalid URL'
                    rows.append({'URL (not visited)':link,'Host':host})
                st.dataframe(rows,hide_index=True)
                st.subheader('Attachments (metadata only)')
                st.dataframe([{'Filename':p.get_filename() or '(unnamed)','Type':p.get_content_type()} for p in msg.iter_attachments()],hide_index=True)
                st.text_area('Extracted body (not rendered)',body[:20000],height=180,disabled=True)
                if (subject+body).strip():
                    result=classify(model,subject+' '+body[:20000])
                    st.metric('Text model prediction',result['label'].title())
                    st.metric('Uncalibrated phishing score',f"{result['phishing_score']:.1%}")
                    if not result['matched_features']: st.warning('No known features; prediction is not informative.')
                st.caption('Header and URL observations are separate from the text classifier. HTML-only messages may contain markup; no reputation or DNS checks are performed.')
            except (ValueError,TypeError,LookupError,UnicodeError) as exc:
                st.error('Unable to parse this email file.')
