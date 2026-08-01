from .base import BaseLogger

class TaskLogger(BaseLogger):

    @classmethod
    def from_task(cls, task_name, task_id=None, min_level="DEBUG", log_file="app.log"):
        logger = cls(
            name=f"task.{task_name.lower()}",
            min_level=min_level,
            log_file=log_file
        )

        logger.bind(
            task_name=task_name,
            task_id=task_id
        )

        return logger

    def task_started(self, **kwargs):
        self.info(f"{self._context.get('task_name')} başladı", **kwargs)

    def task_finished(self, execution_time=None, result=None, **kwargs):
        self.success(
            f"{self._context.get('task_name')} tamamlandı", 
            execution_time=execution_time, 
            result=result, 
            **kwargs
        )

    def task_failed(self, exception=None, **kwargs):
        self.exception(f"{self._context.get('task_name')} uğursuz oldu", exc=exception, **kwargs)

    def task_retried(self, attempt_number=None, **kwargs):
        self.warning(
            f"{self._context.get('task_name')} - {attempt_number}-ci təkrar cəhd", 
            attempt_number=attempt_number, 
            **kwargs
        )