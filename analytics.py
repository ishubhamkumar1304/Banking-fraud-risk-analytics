"""Generate synthetic transactions, evaluate a fraud-review classifier and export reports."""
import argparse
import json
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, confusion_matrix, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

BASE = Path(__file__).resolve().parent
FEATURES = ["amount", "channel", "merchant_category"]
COLUMNS = ["transaction_id", "date", "customer_id", *FEATURES, "review_label"]


def generate_data(count=1200, seed=42):
    if count < 100:
        raise ValueError("Generate at least 100 records")
    rng = np.random.default_rng(seed)
    data = pd.DataFrame({
        "transaction_id": [f"T{i:06d}" for i in range(count)],
        "date": pd.Timestamp("2026-01-01") + pd.to_timedelta(rng.integers(0, 180, count), unit="D"),
        "customer_id": [f"C{i:04d}" for i in rng.integers(1, 301, count)],
        "amount": rng.lognormal(7.6, 1.0, count).round(2),
        "channel": rng.choice(["Card", "Online", "Branch"], count),
        "merchant_category": rng.choice(["Retail", "Travel", "Utilities", "Dining"], count),
        "review_label": rng.binomial(1, .12, count),
    })
    # A deliberately simplified supervised-learning fixture, not a model of actual fraud.
    labeled = data.review_label.eq(1)
    data.loc[labeled, "amount"] *= rng.uniform(1.1, 2.0, labeled.sum())
    data["amount"] = data.amount.round(2)
    return data


def validate(data):
    missing = set(COLUMNS) - set(data)
    if missing:
        raise ValueError(f"Missing columns: {sorted(missing)}")
    data = data[COLUMNS].copy()
    data["amount"] = pd.to_numeric(data.amount, errors="coerce")
    data["date"] = pd.to_datetime(data.date, errors="coerce")
    data["review_label"] = pd.to_numeric(data.review_label, errors="coerce")
    valid = (data.notna().all(axis=1) & np.isfinite(data.amount) & data.amount.gt(0)
             & data.review_label.isin([0, 1]))
    for col in ["transaction_id", "customer_id", "channel", "merchant_category"]:
        data[col] = data[col].astype("string").str.strip()
        valid &= data[col].ne("").fillna(False)
    clean = data.loc[valid].drop_duplicates("transaction_id").copy()
    if clean.review_label.value_counts().reindex([0, 1], fill_value=0).min() < 5:
        raise ValueError("Need at least five unique transactions in each class")
    clean["review_label"] = clean.review_label.astype(int)
    return clean


def analyze(data):
    clean = validate(data)
    train, test = train_test_split(clean, test_size=.30, random_state=42,
                                   stratify=clean.review_label)
    model = Pipeline([
        ("features", ColumnTransformer([
            ("amount", StandardScaler(), ["amount"]),
            ("category", OneHotEncoder(handle_unknown="ignore"), ["channel", "merchant_category"]),
        ])),
        ("classifier", LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42)),
    ])
    model.fit(train[FEATURES], train.review_label)
    score = model.predict_proba(test[FEATURES])[:, 1]
    pred = model.predict(test[FEATURES])
    tn, fp, fn, tp = confusion_matrix(test.review_label, pred, labels=[0, 1]).ravel()
    metrics = {"input_rows": len(data), "valid_rows": len(clean), "rejected_rows": len(data)-len(clean),
               "train_rows": len(train), "test_rows": len(test), "total_amount": round(float(clean.amount.sum()), 2),
               "labeled_review": int(clean.review_label.sum()), "flagged_test": int(pred.sum()),
               "precision": round(float(precision_score(test.review_label, pred, zero_division=0)), 4),
               "recall": round(float(recall_score(test.review_label, pred, zero_division=0)), 4),
               "f1": round(float(f1_score(test.review_label, pred, zero_division=0)), 4),
               "roc_auc": round(float(roc_auc_score(test.review_label, score)), 4),
               "average_precision": round(float(average_precision_score(test.review_label, score)), 4),
               "tn": int(tn), "fp": int(fp), "fn": int(fn), "tp": int(tp)}
    # Reports are descriptive, use all validated records; evaluation is held-out only.
    with sqlite3.connect(":memory:") as conn:
        clean.assign(date=clean.date.dt.strftime("%Y-%m-%d")).to_sql("transactions", conn, index=False)
        channels = pd.read_sql_query("""SELECT channel, COUNT(*) AS transactions,
              ROUND(SUM(amount), 2) AS total_amount, SUM(review_label) AS review_labels
              FROM transactions GROUP BY channel ORDER BY channel""", conn)
        monthly = pd.read_sql_query("""SELECT substr(date,1,7) AS month, COUNT(*) AS transactions,
              ROUND(SUM(amount),2) AS total_amount, SUM(review_label) AS review_labels
              FROM transactions GROUP BY substr(date,1,7) ORDER BY month""", conn)
    tables = {"channel_summary": channels, "monthly_summary": monthly,
              "model_metrics": pd.DataFrame([metrics]),
              "confusion_matrix": pd.DataFrame([{"actual": "Negative", "predicted_negative": int(tn), "predicted_positive": int(fp)},
                                                {"actual": "Positive", "predicted_negative": int(fn), "predicted_positive": int(tp)}])}
    # A coefficient chart is deliberately omitted: this educational demo focuses on aggregate evaluation.
    return metrics, tables


def publish(metrics, tables, output, docs):
    output.mkdir(parents=True, exist_ok=True)
    docs.mkdir(parents=True, exist_ok=True)
    for name, table in tables.items():
        table.to_csv(output / f"{name}.csv", index=False)
    (output / "metrics.json").write_text(json.dumps(metrics, indent=2))
    with pd.ExcelWriter(output / "banking_analytics.xlsx", engine="openpyxl") as writer:
        from openpyxl.styles import Font, PatternFill
        for name, table in tables.items():
            table.to_excel(writer, sheet_name=name, index=False)
        for sheet in writer.book.worksheets:
            sheet.freeze_panes = "A2"
            sheet.auto_filter.ref = sheet.dimensions
            for cell in sheet[1]:
                cell.fill = PatternFill("solid", fgColor="123D50")
                cell.font = Font(color="FFFFFF", bold=True)
            for column in sheet.columns:
                sheet.column_dimensions[column[0].column_letter].width = max(16, min(36, max(len(str(c.value)) for c in column)+3))
    payload = {"metrics": metrics,
               **{name: json.loads(table.to_json(orient="records")) for name, table in tables.items()}}
    (docs / "data.js").write_text("window.BANKING_DATA = "+json.dumps(payload, indent=2)+";\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=BASE/"data/transactions.csv")
    parser.add_argument("--generate", action="store_true")
    parser.add_argument("--output", type=Path, default=BASE/"outputs")
    parser.add_argument("--docs", type=Path, default=BASE/"docs")
    args = parser.parse_args()
    if args.generate:
        args.input.parent.mkdir(parents=True, exist_ok=True)
        generate_data().to_csv(args.input, index=False)
    metrics, tables = analyze(pd.read_csv(args.input))
    publish(metrics, tables, args.output, args.docs)
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
