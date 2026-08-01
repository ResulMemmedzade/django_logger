from .base import BaseLogger

class ScraperLogger(BaseLogger):

    @classmethod
    def from_service(cls, target_site=None, scraper_name=None, min_level="DEBUG", log_file="app.log"):
        logger = cls(
            name=f"external_service.{scraper_name.lower() if scraper_name else 'scraper'}", 
            min_level=min_level, 
            log_file=log_file
        )

        logger.bind(
            target_site=target_site,
            scraper_name=scraper_name
        )

        return logger

    def scraping_started(self, url=None, **kwargs):
        self.info(f"{self._context.get('scraper_name')} işə başladı", url=url, **kwargs)

    def item_extracted(self, item_id=None, **kwargs):
        self.success(
            f"{self._context.get('scraper_name')} {item_id} ID-li obyekti çıxardı", 
            item_id=item_id, 
            **kwargs
        )

    def block_detected(self, status_code=None, ip_address=None, url=None, **kwargs):
        self.warning(
            f"{self._context.get('scraper_name')} {url or self._context.get('target_site')} tərəfindən bloklandı", 
            status_code=status_code, 
            ip_address=ip_address, 
            url=url, 
            **kwargs
        )

    def parsing_failed(self, url=None, reason=None, **kwargs):
        self.error(
            f"{self._context.get('scraper_name')} {url} saytının parsingində xəta yaşadı", 
            url=url, 
            reason=reason, 
            **kwargs
        )

    def scraping_finished(self, total_items=0, execution_time=None, **kwargs):
        self.success(
            f"{self._context.get('scraper_name')} işini tamamladı", 
            total_items=total_items, 
            execution_time=execution_time, 
            **kwargs
        )