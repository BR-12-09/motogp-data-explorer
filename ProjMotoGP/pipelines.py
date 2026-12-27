"""Reject invalid records before the complete season is published."""
from scrapy.exceptions import DropItem


class UniqueItems:
    def __init__(self):
        self.seen = set()

    def process_item(self, item, spider):
        identity = item.get("id")
        if not identity or identity in self.seen:
            raise DropItem(f"Missing or duplicate {spider.name} identifier: {identity}")
        self.seen.add(identity)
        return item


class CrawlStatus:
    """Scrapy can return exit code 0 even after a callback failed."""
    @classmethod
    def from_crawler(cls, crawler):
        from scrapy import signals
        extension = cls()
        extension.crawler = crawler
        crawler.signals.connect(extension.closed, signal=signals.spider_closed)
        return extension

    def closed(self, spider, reason):
        import json
        from pathlib import Path

        destination = self.crawler.settings.get("STATS_FILE")
        if not destination:
            return
        stats = self.crawler.stats.get_stats()
        failed = (reason != "finished" or bool(stats.get("log_count/ERROR"))
                  or bool(stats.get("httperror/response_ignored_count")))
        Path(destination).write_text(json.dumps({"failed": failed}), encoding="utf-8")
