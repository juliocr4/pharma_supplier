DROP DATABASE IF EXISTS pharma;
CREATE DATABASE pharma;

\c pharma;

DROP SCHEMA IF EXISTS pharma_supplier;
CREATE SCHEMA IF NOT EXISTS pharma_supplier;

DROP TABLE IF EXISTS pharma_supplier.websites;
CREATE TABLE pharma_supplier.websites (
    website_id SERIAL PRIMARY KEY,
    root_url VARCHAR(512) NOT NULL,
    store_name VARCHAR(512),
    scraped_at TIMESTAMPTZ DEFAULT now(),
    CONSTRAINT uq_root_url UNIQUE (root_url)
);

DROP TABLE IF EXISTS pharma_supplier.robots;
CREATE TABLE pharma_supplier.robots (
    robot_id SERIAL PRIMARY KEY,
	website_id INT,
	url VARCHAR(512),
	found_robots BOOLEAN,
	filename VARCHAR(512),
	status_code INT,
	error TEXT,
	scraped_at TIMESTAMPTZ DEFAULT now(),
	CONSTRAINT fk_website
    FOREIGN KEY (website_id)
    REFERENCES pharma_supplier.websites(website_id)
);

DROP TABLE IF EXISTS pharma_supplier.sitemaps;
CREATE TABLE pharma_supplier.sitemaps (
    sitemap_id SERIAL PRIMARY KEY,
	website_id references pharma_supplier.websites(website_id) INT,
	url VARCHAR(512),
	founded_in_robots BOOLEAN
	CONSTRAINT sitemaps_url_unique UNIQUE (url)
	);

DROP TABLE IF EXISTS pharma_supplier.sitemap_items;
CREATE TABLE pharma_supplier.sitemap_items (
    item_id SERIAL PRIMARY KEY,
	sitemap_id INT REFERENCES pharma_supplier.sitemaps(sitemap_id),
	website_id INT references pharma_supplier.websites(website_id),
	url VARCHAR(512),
	CONSTRAINT sitemap_item_unique_url UNIQUE (url)
	);

\c postgres;
