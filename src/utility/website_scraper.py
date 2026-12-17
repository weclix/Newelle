from urllib.parse import urljoin

import httpx2

# Tags kept during HTML cleanup. Everything else is unwrapped.
_TAG_WHITELIST = {
    "a", "p", "ul", "ol", "li", "b", "strong", "i", "em",
    "table", "tr", "th", "td", "h1", "h2", "h3", "h4", "h5",
}
# Tags removed entirely during HTML cleanup.
_TAG_DROP = {"img", "script", "style", "iframe", "meta", "head"}


def resolve_favicon_url(page_url, favicon_url=None):
    """Return an absolute favicon URL for a page."""
    favicon_url = favicon_url.strip() if favicon_url else "/favicon.ico"
    return urljoin(page_url, favicon_url or "/favicon.ico")


def _serialize_tag(tag, whitelist, drop):
    """Serialize an element while filtering to ``whitelist`` and dropping ``drop``.

    ``scrape_rs`` is a read-only CSS selector parser, so the DOM cannot be
    mutated the way ``BeautifulSoup`` allowed (``unwrap``/``decompose``).
    Instead we walk the tree and rebuild a minimal HTML string: whitelisted
    elements keep their tags and attributes, everything else is unwrapped to
    its text content, and dropped elements are omitted entirely.
    """
    name = tag.name
    inner = _serialize_children(tag, whitelist, drop)
    if name in drop:
        return ""
    if name in whitelist:
        attrs = "".join(
            f' {key}="{val.replace("&", "&amp;").replace("\"", "&quot;")}"'
            for key, val in tag.attrs.items()
        )
        return f"<{name}{attrs}>{inner}</{name}>"
    return inner


def _serialize_children(tag, whitelist, drop):
    """Serialize the children of ``tag``, preserving interleaved text."""
    inner_html = tag.inner_html
    children = tag.children
    if not children:
        return inner_html
    parts = []
    pos = 0
    for child in children:
        outer = child.outer_html
        # Locate the child's original markup inside the parent's inner HTML so
        # we can keep the surrounding text nodes in the right place.
        idx = inner_html.find(outer, pos)
        if idx == -1:
            break
        if idx > pos:
            parts.append(inner_html[pos:idx])
        parts.append(_serialize_tag(child, whitelist, drop))
        pos = idx + len(outer)
    parts.append(inner_html[pos:])
    return "".join(parts)


class WebsiteScraper:
    def __init__(self, url, fallback_word_threshold=100) -> None:
        self.url = url
        self.html = None
        self.article = None
        self.fallback_word_threshold = fallback_word_threshold
        self._text = None
        self._favicon = None
        self._parsed = False

    def get_page_source(self):
        self.html = httpx2.get(self.url).text
        return self.html

    def set_html(self, html):
        self.html = html
        self._parsed = False

    def parse_article(self):
        if self._parsed:
            return
        self._parsed = True
        if self.html is None:
            try:
                self.get_page_source()
            except Exception as e:
                print(f"  Failed to download {self.url}: {e}")
                self.html = ""
        if not self.html:
            return
        try:
            import trafilatura

            self.article = trafilatura.extract_metadata(
                self.html, default_url=self.url
            )
            self._text = trafilatura.extract(
                self.html, url=self.url, output_format="txt"
            )
            self._favicon = self._extract_favicon(self.html)
        except Exception as e:
            print(f"  An unexpected error occurred while parsing {self.url}: {e}")

    def _extract_favicon(self, html_content):
        import scrape_rs

        soup = scrape_rs.Soup(html_content)
        for link in soup.find_all("link"):
            rel = link.get("rel") or ""
            rels = {part.lower() for part in rel.split()}
            if link.get("href") and any("icon" in part for part in rels):
                return link["href"]
        return None

    def get_favicon(self):
        self.parse_article()
        if self.article is None:
            return ""
        return resolve_favicon_url(self.url, self._favicon)

    def get_description(self):
        self.parse_article()
        if self.article is None:
            return ""
        return self.article.description

    def get_title(self):
        self.parse_article()
        if self.article is None:
            return ""
        return self.article.title

    def get_text(self):
        self.parse_article()
        if self.article is None:
            return ""
        text = self._text or ""
        if len(text.split()) > self.fallback_word_threshold:
            return text
        else:
            return self.clean_html_to_markdown(self.html)

    def clean_html_to_markdown(self, html_content, include_links=False):
        import scrape_rs
        from markdownify_rs import markdownify as md

        whitelist = set(_TAG_WHITELIST)
        if not include_links:
            whitelist.discard("a")

        soup = scrape_rs.Soup(html_content)
        if soup.root is None:
            cleaned = html_content
        else:
            cleaned = _serialize_tag(soup.root, whitelist, _TAG_DROP)
        markdown_content = md(cleaned)

        # Extract links and format them as a list.
        links = []
        if include_links:
            for a_tag in soup.find_all("a"):
                link_text = a_tag.text.strip()
                link_url = a_tag.get("href")
                if link_url:
                    links.append(f"- [{link_text}]({link_url})")

        final_content = markdown_content
        if links:
            final_content += "\n\n#### Link List: " + "\n".join(links)

        return final_content
