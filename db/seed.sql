INSERT INTO customers (full_name, email) VALUES
    ('Tendai Moyo', 'tendai.moyo@example.com'),
    ('Rudo Chikwanha', 'rudo.chikwanha@example.com'),
    ('Farai Dube', 'farai.dube@example.com'),
    ('Nomsa Ncube', 'nomsa.ncube@example.com');
INSERT INTO recipients (customer_id, full_name, phone) VALUES
    (1, 'Grace Moyo', '+263770000001'),
    (1, 'Peter Moyo', '+263770000002'),
    (2, 'Tafara Chikwanha', '+263770000003'),
    (2, 'Chipo Ndlovu', '+263770000004'),
    (3, 'Lindiwe Dube', '+263770000005');
INSERT INTO transfers (customer_id, recipient_id, amount_cents, fee_cents, total_cents, status, created_at) VALUES
    (1, 1, 10000, 300, 10300, 'PAID', strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-45 days')),
    (1, 2, 5000, 200, 5200, 'PAID', strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-35 days')),
    (1, 1, 20000, 600, 20600, 'PAID', strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-3 days')),
    (1, 2, 50000, 1500, 51500, 'PENDING', strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-3 hours')),
    (1, 1, 2000, 200, 2200, 'CANCELLED', strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-2 days')),
    (2, 3, 100000, 3000, 103000, 'PAID', strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-2 days')),
    (2, 4, 7500, 225, 7725, 'PENDING', strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-30 minutes')),
    (2, 3, 1000, 200, 1200, 'FAILED', strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-5 days')),
    (2, 4, 15000, 450, 15450, 'PENDING', strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-2 days')),
    (3, 5, 30000, 900, 30900, 'PAID', strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-1 day')),
    (3, 5, 6000, 200, 6200, 'PAID', strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-40 days')),
    (3, 5, 40000, 1200, 41200, 'PENDING', strftime('%Y-%m-%dT%H:%M:%SZ', 'now', '-90 minutes'));