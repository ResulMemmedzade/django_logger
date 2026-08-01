from .base import BaseLogger

class SecurityLogger(BaseLogger):

    @classmethod
    def from_security(cls, request=None, ip_address=None, user_agent=None, min_level="DEBUG", log_file="app.log"):
        if request:
            if not ip_address:
                ip_address = request.META.get("HTTP_X_FORWARDED_FOR")
                if ip_address:
                    ip_address = ip_address.split(",")[0]
                else:
                    ip_address = request.META.get("REMOTE_ADDR")
            
            if not user_agent:
                user_agent = request.META.get("HTTP_USER_AGENT")

        logger = cls(
            name="security.audit", 
            min_level=min_level, 
            log_file=log_file
        )

        logger.bind(
            ip_address=ip_address,
            user_agent=user_agent
        )

        return logger

    def login_failed(self, username=None, **kwargs):
        self.warning(f"Uğursuz giriş cəhdi - İstifadəçi: {username}", username=username, **kwargs)

    def login_success(self, username=None, **kwargs):
        self.success(f"Uğurlu giriş - İstifadəçi: {username}", username=username, **kwargs)

    def permission_denied(self, action=None, resource=None, user=None, **kwargs):
        username = getattr(user, 'username', str(user)) if user else "Naməlum"
        self.warning(
            f"İcazə rədd edildi: {username} -> {action} ({resource})", 
            action=action, 
            resource=resource, 
            username=username,
            **kwargs
        )

    def suspicious_activity(self, reason=None, **kwargs):
        self.critical(f"Şübhəli fəaliyyət aşkarlandı: {reason}", reason=reason, **kwargs)