import requests
from bs4 import BeautifulSoup
import re
import sys

def fetch_web_text(url: str) -> str:
    """
    Fetches the plain text content from a given URL, meticulously excluding
    script, style, and other common non-content elements (e.g., navigation,
    footer, header, forms) to focus on meaningful article body text.

    Args:
        url (str): The URL of the webpage to fetch.

    Returns:
        str: The extracted and cleaned plain text content, or an empty string
             if an error occurs during fetching or parsing. Errors are printed
             to stderr.
    """
    try:
        # Set a reasonable timeout to prevent hanging indefinitely on unresponsive servers.
        # Allow redirects up to the default limit (typically 30).
        response = requests.get(url, timeout=15)
        response.raise_for_status()  # Raise an HTTPError for bad responses (4xx or 5xx)

        soup = BeautifulSoup(response.text, 'html.parser')

        # List of tags that commonly contain boilerplate, navigation, styling,
        # or interactive elements, rather than core article content.
        unwanted_tags = [
            "script", "style", "head", "title", "meta", "noscript",
            "header", "nav", "footer", "aside", "form", "button", "input",
            "select", "option", "textarea", "img", "svg", "iframe", "embed",
            "object", "canvas", "audio", "video"
        ]

        # Remove elements by extracting them from the soup tree.
        # Iterating over a copy of the list of tags helps avoid issues if
        # element.extract() modifies the underlying structure in a way that
        # affects further find_all calls if not handled carefully, though
        # in this loop it's generally safe.
        for tag in unwanted_tags:
            for element in soup.find_all(tag):
                element.extract()

        # Get all remaining visible text from the document.
        # This will include text from elements like <a>, <span>, <div> etc.,
        # that were not explicitly removed.
        text = soup.get_text()

        # Clean up whitespace: replace multiple whitespace characters (including
        # newlines, tabs, and multiple spaces) with a single space.
        # Then, strip any leading or trailing whitespace from the entire string.
        cleaned_text = re.sub(r'\s+', ' ', text).strip()

        return cleaned_text

    except requests.exceptions.Timeout:
        print(f"Error: Request to {url} timed out after 15 seconds.", file=sys.stderr)
        return ""
    except requests.exceptions.TooManyRedirects:
        print(f"Error: Too many redirects encountered for {url}.", file=sys.stderr)
        return ""
    except requests.exceptions.HTTPError as e:
        print(f"Error: HTTP error {e.response.status_code} for {url} - {e.response.reason}", file=sys.stderr)
        return ""
    except requests.exceptions.ConnectionError as e:
        print(f"Error: Could not connect to {url}. Please check your internet connection or the URL. Details: {e}", file=sys.stderr)
        return ""
    except requests.exceptions.RequestException as e:
        # Catch any other requests-related errors not specifically handled above
        print(f"Error: A general request error occurred while fetching {url}. Details: {e}", file=sys.stderr)
        return ""
    except Exception as e:
        # Catch any other unexpected errors during parsing or text processing
        print(f"Error: An unexpected error occurred while processing {url}. Details: {e}", file=sys.stderr)
        return ""