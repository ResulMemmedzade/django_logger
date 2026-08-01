from .base import BaseLogger

class ModelLogger(BaseLogger):

    @classmethod
    def from_model(cls, user=None, model_name=None, model_instance=None, min_level="DEBUG", log_file="app.log"):
        logger = cls(
            name=f"model.{model_name.lower()}", 
            min_level=min_level, 
            log_file=log_file
        )

        logger.bind(
            model_name=model_name,
            model_instance=model_instance,
            user=user if isinstance(user, str) else getattr(user, 'username', None),
            user_id=getattr(user, 'id', None) if user else None
        )

        return logger


    def record_created(self, **kwargs):
        self.success(f"{self._context.get('model_name')} yaradıldı", **kwargs)

    def record_deleted(self, **kwargs):
        self.warning(f"{self._context.get('model_name')} silindi", **kwargs)

    def record_updated(self, old_values: dict, new_values: dict, **kwargs):
        changes = {}
        for key in new_values:
            old_value = old_values.get(key)
            new_value = new_values.get(key)
            if old_value != new_value:
                changes[key] = {"old": old_value, "new": new_value}

        if not changes:
            return

        self.info(f"{self._context.get('model_name')} yeniləndi", changes=changes, **kwargs)