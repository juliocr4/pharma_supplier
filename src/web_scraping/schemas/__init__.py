from web_scraping.schemas.product import ProductUpdate, ProductCreate, ProductRead
from web_scraping.schemas.robot import RobotCreate
from web_scraping.schemas.sitemap import SitemapCreate
from web_scraping.schemas.website import WebsiteCreate, WebsiteUpdate
from web_scraping.schemas.sitemap_item import SitemapItemCreate
from web_scraping.schemas.location import LocationCreate

__all__ = ["ProductRead", "ProductCreate", "SitemapCreate", "ProductUpdate", "RobotCreate", "WebsiteCreate",
           "SitemapItemCreate"]