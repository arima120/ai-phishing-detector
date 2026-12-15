# AI Phishing Detector 2.0

[![Live Demo](https://img.shields.io/badge/Live%20Demo-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://arima120-ai-phishing-detector.streamlit.app/)
![Python](https://img.shields.io/badge/Python-3.11-blue) ![ML](https://img.shields.io/badge/ML-scikit--learn-orange)

An educational Spanish-language email phishing classifier with an interactive Streamlit dashboard, reproducible model training and held-out evaluation.

## Features
- Subject and body classification with TF-IDF and logistic regression.
- Model score and warning for messages without known features.
- Evaluation dashboard with confusion matrix and cross-validation comparison.
- JSON model parameters for inference without pickle.

## Dataset and methodology
Source: [SpaPhish dataset, Mendeley Data](https://doi.org/10.17632/hz2d6gz7pc.5). Cite the original dataset and its authors using the linked record. Original emails are not included in this repository.

Only subject and body are used as features. Normalized exact duplicates are removed. A stratified 80/20 split (seed 42) reserves 279 emails for testing; five-fold cross-validation on the 1,116 training emails compares logistic regression and multinomial Naive Bayes. TF-IDF is fitted inside each training fold.

| Model | Training CV F1 |
|---|---:|
| Logistic regression | 93.19% |
| Multinomial Naive Bayes | 90.22% |

## Held-out evaluation
| Metric | Value |
|---|---:|
| Accuracy | 94.98% |
| Phishing precision | 98.53% |
| Phishing recall | 91.78% |
| Phishing F1 | 95.04% |

Confusion matrix (rows actual, columns predicted):

| | Legitimate | Phishing |
|---|---:|---:|
| Legitimate | 131 | 2 |
| Phishing | 12 | 134 |

## Run locally
```bash
python -m pip install -r requirements.txt
python detector.py "Verifique su cuenta para evitar el bloqueo"
python -m unittest -v
python -m streamlit run app.py
```

## Reproduce training
Download the CSV from the original dataset record, then run:
```bash
python -m pip install pandas scikit-learn
python train_model.py "Spaphish dataset - DiB.csv"
```

## Limitations
The held-out test is from the same corpus; related campaigns may cross partitions. No external, temporal or English evaluation has been performed. Scores are not calibrated probabilities of an attack. Twelve phishing messages were missed in the held-out test. Use synthetic messages in the public demo and never rely on this prototype alone for security decisions.

AI-assisted learning project.

## Application preview

### Message analysis
![Message analysis](phishing-analysis.png)

### Model evaluation
![Model evaluation](phishing-evaluation.png)

### Methodology
![Methodology](phishing-methodology.png)
