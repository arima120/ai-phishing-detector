import json, sys
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.metrics import classification_report, confusion_matrix


def load_dataset(path):
    df = path.copy() if isinstance(path, pd.DataFrame) else pd.read_csv(path)
    required = {"subject", "body", "Label"}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {', '.join(sorted(missing))}")

    labels = set(df["Label"].dropna().unique())
    if df["Label"].isna().any() or labels != {0, 1}:
        raise ValueError("Label must contain only the two classes 0 and 1, without missing values.")

    df["text"] = (df["subject"].fillna("").astype(str) + " " + df["body"].fillna("").astype(str)).str.strip()
    df["key"] = df["text"].str.lower().str.replace(r"\s+", " ", regex=True)
    df = df[df.key.ne("")].drop_duplicates("key", keep=False)

    counts = df["Label"].value_counts()
    if len(counts) != 2 or counts.min() < 5:
        raise ValueError("At least five non-empty examples per class are required for five-fold cross-validation.")
    return df


def main(path):
    df = load_dataset(path)
    x, t, y, z = train_test_split(df.text, df.Label, test_size=.2, random_state=42, stratify=df.Label)
    models = {"logistic": LogisticRegression(max_iter=1000, random_state=42), "naive_bayes": MultinomialNB()}
    scores = {}
    for name, model in models.items():
        pipe = make_pipeline(TfidfVectorizer(max_features=6000, ngram_range=(1, 2), min_df=2), model)
        scores[name] = float(cross_val_score(pipe, x, y, cv=StratifiedKFold(5, shuffle=True, random_state=42), scoring="f1").mean())

    name = max(scores, key=scores.get)
    pipe = make_pipeline(TfidfVectorizer(max_features=6000, ngram_range=(1, 2), min_df=2), models[name]).fit(x, y)
    vectorizer, model = pipe.steps[0][1], pipe.steps[1][1]
    pred = pipe.predict(t)
    out = {
        "vocabulary": vectorizer.vocabulary_,
        "idf": vectorizer.idf_.tolist(),
        "kind": name,
        "weights": (model.coef_[0] if name == "logistic" else model.feature_log_prob_[1] - model.feature_log_prob_[0]).tolist(),
        "bias": float(model.intercept_[0] if name == "logistic" else model.class_log_prior_[1] - model.class_log_prior_[0]),
        "metrics": {
            "train": len(x),
            "test": len(t),
            "cv": scores,
            "report": classification_report(z, pred, output_dict=True),
            "matrix": confusion_matrix(z, pred).tolist()
        }
    }
    out["vocabulary"] = {key: int(index) for key, index in out["vocabulary"].items()}
    with open("model.json", "w", encoding="utf8") as file:
        json.dump(out, file, ensure_ascii=False, separators=(",", ":"))
    print(out["metrics"])


if __name__ == "__main__":
    main(sys.argv[1])
