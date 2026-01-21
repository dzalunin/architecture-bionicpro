INSERT INTO customers (customer_id, full_name, email, country, updated_at) VALUES
('c001', 'Alex Ivanov',      'alex.ivanov@example.com',      'RU', current_timestamp at time zone 'utc' - interval '5 days'),
('c002', 'Ivan Smirnov',     'ivan.smirnov@example.com',     'RU', current_timestamp at time zone 'utc' - interval '4 days'),
('c003', 'Anton Petrov',     'anton.petrov@example.com',     'RU', current_timestamp at time zone 'utc' - interval '3 days'),
('c004', 'Elena Sidorova',   'elena.sidorova@example.com',   'RU', current_timestamp at time zone 'utc' - interval '2 days'),
('c005', 'Dmitry Kuznetsov', 'd.kuznetsov@example.com',      'RU', current_timestamp at time zone 'utc' - interval '1 days'),
('c006', 'Anna Volkova',     'anna.volkova@example.com',     'RU', current_timestamp at time zone 'utc' - interval '10 hours'),
('c007', 'Sergey Orlov',     'sergey.orlov@example.com',     'RU', current_timestamp at time zone 'utc' - interval '9 hours'),
('c008', 'Maria Fedorova',   'maria.fedorova@example.com',   'RU', current_timestamp at time zone 'utc' - interval '8 hours'),
('c009', 'Nikolay Pavlov',   'nikolay.pavlov@example.com',   'RU', current_timestamp at time zone 'utc' - interval '7 hours'),
('c010', 'Olga Morozova',    'olga.morozova@example.com',    'RU', current_timestamp at time zone 'utc' - interval '6 hours'),
('c011', 'Pavel Lebedev',    'pavel.lebedev@example.com',    'RU', current_timestamp at time zone 'utc' - interval '5 hours'),
('c012', 'Irina Kozlova',    'irina.kozlova@example.com',    'RU', current_timestamp at time zone 'utc' - interval '4 hours'),
('c013', 'Andrey Novikov',   'andrey.novikov@example.com',   'RU', current_timestamp at time zone 'utc' - interval '3 hours'),
('c014', 'Natalia Egorova',  'natalia.egorova@example.com',  'RU', current_timestamp at time zone 'utc' - interval '2 hours'),
('c015', 'Viktor Denisov',   'viktor.denisov@example.com',   'RU', current_timestamp at time zone 'utc' - interval '1 hour'),
('c016', 'Roman Klimov',     'roman.klimov@example.com',     'RU', current_timestamp at time zone 'utc' - interval '50 minutes'),
('c017', 'Yulia Maksimova',  'yulia.maksimova@example.com',  'RU', current_timestamp at time zone 'utc' - interval '40 minutes'),
('c018', 'Artem Zakharov',   'artem.zakharov@example.com',   'RU', current_timestamp at time zone 'utc' - interval '30 minutes'),
('c019', 'Svetlana Belova',  'svetlana.belova@example.com',  'RU', current_timestamp at time zone 'utc' - interval '20 minutes'),
('c020', 'Kirill Polyakov',  'kirill.polyakov@example.com',  'RU', current_timestamp at time zone 'utc' - interval '10 minutes')

ON CONFLICT (customer_id) DO UPDATE
SET
  full_name  = EXCLUDED.full_name,
  email      = EXCLUDED.email,
  country    = EXCLUDED.country,
  updated_at = EXCLUDED.updated_at;
