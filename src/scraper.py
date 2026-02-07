"""
Web scraping utilities using BeautifulSoup.
"""
from bs4 import BeautifulSoup
import requests


class WebScraper:
    """Class for web scraping functionality."""
    
    def __init__(self, user_agent="PathwaysInPython/1.0"):
        """Initialize the web scraper."""
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': user_agent})
    
    def fetch_and_parse(self, url):
        """
        Fetch a URL and parse it with BeautifulSoup.
        
        Args:
            url: The URL to fetch
            
        Returns:
            BeautifulSoup object or None if failed
        """
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            return BeautifulSoup(response.content, 'html.parser')
        except requests.RequestException as e:
            print(f"Error fetching {url}: {e}")
            return None
    
    def parse_html(self, html_content):
        """
        Parse HTML content with BeautifulSoup.
        
        Args:
            html_content: HTML string to parse
            
        Returns:
            BeautifulSoup object
        """
        return BeautifulSoup(html_content, 'html.parser')
    
    def extract_text(self, soup):
        """
        Extract all text from a BeautifulSoup object.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Extracted text as string
        """
        return soup.get_text(strip=True)
    
    def find_links(self, soup):
        """
        Find all links in a BeautifulSoup object.
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            List of link URLs
        """
        return [link.get('href') for link in soup.find_all('a') if link.get('href')]
