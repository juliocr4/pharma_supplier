DROP DATABASE IF EXISTS pharma;
CREATE DATABASE pharma;

\c pharma;

DROP SCHEMA IF EXISTS pharma_supplier;
CREATE SCHEMA IF NOT EXISTS pharma_supplier;

DROP TABLE IF EXISTS pharma_supplier.websites;
CREATE TABLE pharma_supplier.websites (
    website_id SERIAL PRIMARY KEY,
    root_url VARCHAR(512) NOT NULL,
    verified_url VARCHAR(512),
    store_name VARCHAR(512),
    scraped_at TIMESTAMPTZ DEFAULT now()
);

DROP TABLE IF EXISTS pharma_supplier.robots
CREATE TABLE pharma_supplier.robots (
	website_id int,
	found_robots boolean,
	status_code int,
	message TEXT, 
	scraped_at TIMESTAMPTZ DEFAULT now(),
	CONSTRAINT fk_website
    FOREIGN KEY (website_id)
    REFERENCES pharma_supplier.websites(website_id)
);

DROP TABLE IF EXISTS pharma_supplier.maps;
CREATE TABLE pharma_supplier.maps (
    map_id SERIAL PRIMARY KEY,
    website_id int,
    map_url VARCHAR(512),
    CONSTRAINT fk_website
    FOREIGN KEY (website_id)
    REFERENCES pharma_supplier.websites(website_id)
);

