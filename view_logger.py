import uuid
from .base import BaseLogger

class ViewLogger(BaseLogger):

    @classmethod
    def from_request(cls, request, view_name, min_level="DEBUG", log_file="app.log"):
        method = request.method
        path = request.path

        user = getattr(request, 'user', None)
        user_id = getattr(user, "id", None)
        username = getattr(user, "username", None)

        ip_address = request.META.get("HTTP_X_FORWARDED_FOR")
        if ip_address:
            ip_address = ip_address.split(",")[0]
        else:
            ip_address = request.META.get("REMOTE_ADDR")

        query_params = request.GET.dict()
        request_id = request.META.get("HTTP_X_REQUEST_ID")
        
        logger = cls(
            name=f'view.{view_name}',
            min_level=min_level,
            log_file=log_file
        )

        logger.bind(
            method=method, 
            path=path, 
            user_id=user_id, 
            username=username,
            user=user,
            ip_address=ip_address, 
            query_params=query_params,
            request_id=request_id
        )

        return logger

    def request_started(self, **kwargs):
        self.info("Request başladı", **kwargs)

    def request_finished(self, status_code=200, **kwargs):
        self.success("Request tamamlandı", status_code=status_code, **kwargs)

    def message(self, text, **kwargs):
        self.info(text, **kwargs)
        
    def validation_error(self, text, **kwargs):
        self.warning(text, **kwargs)
        
    def not_found(self, text, **kwargs):
        self.warning(text, **kwargs)

    def permission_denied(self, text, **kwargs):
        self.warning(text, **kwargs)

    def request_error(self, text, exception=None, **kwargs):
        self.exception(text, exc=exception, **kwargs)