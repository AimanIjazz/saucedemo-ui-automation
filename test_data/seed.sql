-- Schema + seed data for the SQLite test-data source.
-- The framework rebuilds test_data/test_data.db from this file when the DB is missing.
-- Rebuild manually with:  python scripts/seed_data.py --sqlite

DROP TABLE IF EXISTS users;
CREATE TABLE users (
    key          TEXT PRIMARY KEY,
    username     TEXT NOT NULL,
    password     TEXT NOT NULL,
    expected     TEXT NOT NULL,      -- "success" or the exact error message
    description  TEXT
);

INSERT INTO users (key, username, password, expected, description) VALUES
 ('standard',    'standard_user',           'secret_sauce',   'success', 'Valid, fully working account'),
 ('locked',      'locked_out_user',         'secret_sauce',   'Epic sadface: Sorry, this user has been locked out.', 'Account blocked by the shop'),
 ('invalid',     'invalid_user',            'wrong_password', 'Epic sadface: Username and password do not match any user in this service', 'Unknown credentials'),
 ('performance', 'performance_glitch_user', 'secret_sauce',   'success', 'Valid account with slow responses'),
 ('problem',     'problem_user',            'secret_sauce',   'success', 'Valid account with UI bugs');

DROP TABLE IF EXISTS customers;
CREATE TABLE customers (
    key          TEXT PRIMARY KEY,
    first_name   TEXT NOT NULL,
    last_name    TEXT NOT NULL,
    postal_code  TEXT NOT NULL
);

INSERT INTO customers (key, first_name, last_name, postal_code) VALUES
 ('default', 'Ali',    'Raza', '54000'),
 ('karachi', 'Ayesha', 'Khan', '75500'),
 ('intl',    'John',   'Doe',  '10001');
