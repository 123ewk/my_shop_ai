"""联网搜索技能 — 多后端搜索，支持爬取指定 URL"""

from .base import BaseSkill
import re


class WebSearchSkill(BaseSkill):
    """搜索互联网信息或抓取指定网页内容"""

    @property
    def name(self) -> str:
        return "web_search"

    @property
    def description(self) -> str:
        return (
            "联网搜索互联网信息。当用户询问实时新闻、最新信息、"
            "技术文档或需要外部知识时使用。也可直接输入 URL 抓取页面内容。"
        )

    # ── DuckDuckGo 后端 ──────────────────────────────
    def _search_ddg(self, query: str, num: int = 5) -> list[dict]:
        from duckduckgo_search import DDGS

        with DDGS() as ddgs:
            raw = list(ddgs.text(query, max_results=num))
        return [
            {"title": r.get("title", ""), "body": r.get("body", ""), "href": r.get("href", "")}
            for r in raw
        ]

    # ── Bing 爬虫后端（无需 API Key） ────────────────
    def _search_bing(self, query: str, num: int = 5) -> list[dict]:
        import base64
        import urllib.parse
        import httpx
        from bs4 import BeautifulSoup

        url = f"https://www.bing.com/search?q={urllib.parse.quote(query)}&count={num}"
        headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/124.0.0.0 Safari/537.36"
            )
        }
        resp = httpx.get(url, headers=headers, timeout=15, follow_redirects=True)
        resp.raise_for_status()

        soup = BeautifulSoup(resp.text, "html.parser")

        def _decode_bing_url(tracking_url: str) -> str:
            """从 Bing 跟踪 URL 中解码出真实 URL"""
            try:
                qs = urllib.parse.parse_qs(urllib.parse.urlparse(tracking_url).query)
                u_b64 = qs.get("u", [""])[0]
                if u_b64:
                    # 补齐 base64 padding
                    padding = 4 - len(u_b64) % 4
                    if padding != 4:
                        u_b64 += "=" * padding
                    return base64.urlsafe_b64decode(u_b64).decode("utf-8")
            except Exception:
                pass
            return tracking_url

        results = []
        for li in soup.select("li.b_algo")[:num]:
            h2 = li.select_one("h2")
            a = h2.select_one("a") if h2 else None
            if not a:
                continue
            title = a.get_text(strip=True)
            raw_href = a.get("href", "")
            href = _decode_bing_url(raw_href)
            snippet_el = li.select_one(".b_caption p")
            body = snippet_el.get_text(strip=True) if snippet_el else ""
            if not body:
                for cls in ("b_lineclamp2", "b_lineclamp3"):
                    el = li.select_one(f".{cls}")
                    if el:
                        body = el.get_text(strip=True)
                        break
            if title and href:
                results.append({"title": title, "body": body, "href": href})
        return results

    # ── 通用格式化 ──────────────────────────────────
    def _format_results(self, results: list[dict]) -> str:
        if not results:
            return "未搜索到相关结果。"
        lines = []
        for i, r in enumerate(results, 1):
            lines.append(f"{i}. {r['title']}\n   {r['body']}\n   {r['href']}")
        return "\n\n".join(lines)

    # ── 抓取 URL ────────────────────────────────────
    def _fetch_url(self, url: str) -> str:
        import httpx
        from bs4 import BeautifulSoup

        try:
            resp = httpx.get(url, timeout=15, follow_redirects=True)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")
            for tag in soup(["script", "style", "nav", "footer", "header"]):
                tag.decompose()
            text = soup.get_text(separator="\n", strip=True)
            text = re.sub(r"\n{3,}", "\n\n", text)
            return text[:3000] + ("..." if len(text) > 3000 else "")
        except Exception as e:
            return f"抓取页面失败：{e}"

    # ── 主入口 ──────────────────────────────────────
    def execute(self, input_text: str, **kwargs) -> str:
        text = input_text.strip()

        # URL 直抓
        if text.startswith(("http://", "https://")):
            return self._fetch_url(text)

        # 多后端搜索：DDG → Bing
        for searcher, name in [
            (self._search_ddg, "DuckDuckGo"),
            (self._search_bing, "Bing"),
        ]:
            try:
                results = searcher(text)
                if results:
                    return f"（来源：{name}）\n\n" + self._format_results(results)
            except Exception:
                continue

        return "所有搜索后端均不可用，请稍后重试。"
