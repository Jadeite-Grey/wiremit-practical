SELECT t.id, c.full_name AS customer, r.full_name AS recipient, t.amount_cents / 100.0 AS amount, t.created_at
FROM transfers t
JOIN customers c ON c.id = t.customer_id
JOIN recipients r ON r.id = t.recipient_id
WHERE t.status = 'PENDING' AND t.created_at < strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-1 hour')
ORDER BY t.created_at;
SELECT c.id, c.full_name AS customer, ROUND(SUM(t.amount_cents) / 100.0, 2) AS total_amount, ROUND(SUM(t.fee_cents) / 100.0, 2) AS total_fees
FROM customers c
JOIN transfers t ON t.customer_id = c.id
WHERE t.status IN ('PENDING', 'PAID') AND t.created_at >= strftime('%Y-%m-01T00:00:00Z', 'now')
GROUP BY c.id, c.full_name
ORDER BY total_amount DESC, c.full_name;
SELECT c.id, c.full_name, c.email
FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM transfers t WHERE t.customer_id = c.id)
ORDER BY c.id;