from pharma_supplier.scrapping.utils.exa import run_exa_agent, save_stores
from pharma_supplier.scrapping.utils.robots import fetch_robots, save_robots, build_session
from pharma_supplier.scrapping.utils.sitemaps import RobotInfo, candidate_sitemaps, extract_sitemap_urls, default_sitemap_urls, read_robots
from pharma_supplier.scrapping.utils.crawl import PageEntry, build_session, local_name, child_text, is_http_url, fetch_xml, crawl_sitemap
from pharma_supplier.scrapping.utils.text_parsing import URL_LIKE_RE, parse_price, clean_url, non_url_text, name_of, deref, lower_keys, clean_text
from pharma_supplier.scrapping.utils.ld_json import (has_type, iter_nodes, flatten_offers, product_offers, offer_price,
                                                     normalize_availability, load_json, registro_from_properties, build_product,
                                                     extract_jsonld_product)

from pharma_supplier.scrapping.utils.html import process_page
from pharma_supplier.scrapping.utils.fetch import scrape_batch
