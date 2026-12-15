# AI Phishing Detector

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://arima120-ai-phishing-detector.streamlit.app/)

Try the interactive application in your browser. Use synthetic data only.

![Python](https://img.shields.io/badge/Python-3.11-blue) ![ML](https://img.shields.io/badge/ML-scikit--learn-orange)

An educational text classification prototype using TF-IDF and logistic regression to flag potentially suspicious messages.

## Run
```bash
python -m pip install -r requirements.txt
python detector.py "urgent verify your account password now"
python -m unittest -v
```

## Pipeline
Text → TF-IDF features → logistic regression → label and model score.

## Limitations
The training set contains only 12 synthetic examples. No independent evaluation has been performed; scores are not calibrated risk probabilities. This is a demonstration, not a production phishing filter. Never use it as the sole basis for security decisions.

AI-assisted learning project.

## Interactive web demo

```bash
python -m pip install -r requirements-ui.txt
python -m streamlit run app.py
```

Open the local URL printed by Streamlit. The interface runs locally; it is not a hosted service.

## Application preview

![Screenshot of ai phishing detector](ai-phishing-detector.png)
