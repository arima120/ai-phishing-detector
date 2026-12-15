import argparse
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

TRAINING = [
    ("urgent verify your account password now", 1),
    ("claim your prize click this link", 1),
    ("account suspended confirm credentials immediately", 1),
    ("unexpected payment verify bank details", 1),
    ("reset password to avoid account closure", 1),
    ("urgent invoice open attachment to claim refund", 1),
    ("team meeting scheduled for tomorrow", 0),
    ("please review the project notes", 0),
    ("lunch reservation confirmed for Friday", 0),
    ("weekly report is ready for discussion", 0),
    ("thanks for attending the workshop", 0),
    ("your library book is due next week", 0),
]

def train():
    texts, labels = zip(*TRAINING)
    model = make_pipeline(TfidfVectorizer(ngram_range=(1, 2)), LogisticRegression(random_state=42))
    return model.fit(texts, labels)

def classify(model, message):
    return {"label": "phishing" if model.predict([message])[0] else "legitimate",
            "phishing_score": float(model.predict_proba([message])[0][1])}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("message")
    args = parser.parse_args()
    print(classify(train(), args.message))
