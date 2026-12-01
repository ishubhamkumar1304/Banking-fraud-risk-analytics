window.BANKING_DATA = {
  "metrics": {
    "input_rows": 1200,
    "valid_rows": 1200,
    "rejected_rows": 0,
    "train_rows": 840,
    "test_rows": 360,
    "total_amount": 3966649.56,
    "labeled_review": 128,
    "flagged_test": 151,
    "precision": 0.0927,
    "recall": 0.3684,
    "f1": 0.1481,
    "roc_auc": 0.5187,
    "average_precision": 0.1365,
    "tn": 185,
    "fp": 137,
    "fn": 24,
    "tp": 14
  },
  "channel_summary": [
    {
      "channel": "Branch",
      "transactions": 400,
      "total_amount": 1386377.21,
      "review_labels": 49
    },
    {
      "channel": "Card",
      "transactions": 395,
      "total_amount": 1222527.44,
      "review_labels": 36
    },
    {
      "channel": "Online",
      "transactions": 405,
      "total_amount": 1357744.91,
      "review_labels": 43
    }
  ],
  "monthly_summary": [
    {
      "month": "2026-01",
      "transactions": 219,
      "total_amount": 689736.71,
      "review_labels": 23
    },
    {
      "month": "2026-02",
      "transactions": 169,
      "total_amount": 590836.71,
      "review_labels": 23
    },
    {
      "month": "2026-03",
      "transactions": 199,
      "total_amount": 699244.86,
      "review_labels": 18
    },
    {
      "month": "2026-04",
      "transactions": 207,
      "total_amount": 678420.04,
      "review_labels": 22
    },
    {
      "month": "2026-05",
      "transactions": 218,
      "total_amount": 693162.68,
      "review_labels": 26
    },
    {
      "month": "2026-06",
      "transactions": 188,
      "total_amount": 615248.56,
      "review_labels": 16
    }
  ],
  "model_metrics": [
    {
      "input_rows": 1200,
      "valid_rows": 1200,
      "rejected_rows": 0,
      "train_rows": 840,
      "test_rows": 360,
      "total_amount": 3966649.56,
      "labeled_review": 128,
      "flagged_test": 151,
      "precision": 0.0927,
      "recall": 0.3684,
      "f1": 0.1481,
      "roc_auc": 0.5187,
      "average_precision": 0.1365,
      "tn": 185,
      "fp": 137,
      "fn": 24,
      "tp": 14
    }
  ],
  "confusion_matrix": [
    {
      "actual": "Negative",
      "predicted_negative": 185,
      "predicted_positive": 137
    },
    {
      "actual": "Positive",
      "predicted_negative": 24,
      "predicted_positive": 14
    }
  ]
};
