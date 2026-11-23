DROP SCHEMA IF EXISTS scraping;
CREATE SCHEMA IF NOT EXISTS scraping;

DROP TABLE IF EXISTS scraping.websites;
CREATE TABLE scraping.websites (
    website_id SERIAL PRIMARY KEY,
    root_url TEXT NOT NULL,
    store_name TEXT,
    scraped_at TIMESTAMPTZ DEFAULT now(),
    CONSTRAINT uq_root_url UNIQUE (root_url)
);