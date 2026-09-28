DROP DATABASE IF EXISTS pharma;
CREATE DATABASE pharma;

\c pharma;

CREATE SCHEMA IF NOT EXISTS pharma_supplier;

CREATE TABLE pharma_supplier.websites (
    ID SERIAL PRIMARY KEY,
    root_url VARCHAR(512) NOT NULL,
    store_name VARCHAR(512),
    scraped_at TIMESTAMPTZ DEFAULT now()
);