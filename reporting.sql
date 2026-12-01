-- SQLite reporting examples for the synthetic transaction CSV.
CREATE TABLE IF NOT EXISTS transactions (
 transaction_id TEXT PRIMARY KEY, date TEXT NOT NULL, customer_id TEXT NOT NULL,
 amount REAL NOT NULL CHECK(amount > 0), channel TEXT NOT NULL,
 merchant_category TEXT NOT NULL, review_label INTEGER CHECK(review_label IN (0,1))
);
-- Import the CSV into transactions before running the following reports.
SELECT channel, COUNT(*) AS transaction_count, ROUND(SUM(amount), 2) AS total_amount,
       SUM(review_label) AS review_labels
FROM transactions GROUP BY channel ORDER BY channel;
SELECT substr(date,1,7) AS month, COUNT(*) AS transaction_count,
       ROUND(SUM(amount),2) AS total_amount
FROM transactions GROUP BY substr(date,1,7) ORDER BY month;
