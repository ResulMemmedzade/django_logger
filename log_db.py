from django.db import models

class Logs(models.Model):
    # Ümumi sahələr
    timestamp = models.DateTimeField(auto_now_add=True)
    level_name = models.CharField(max_length=10)
    logger_name = models.CharField(max_length=255)
    message = models.TextField()

    # 1. ViewLogger və SecurityLogger üçün sahələr
    method = models.CharField(max_length=10, null=True, blank=True)
    path = models.CharField(max_length=255, null=True, blank=True)
    user = models.CharField(max_length=255, null=True, blank=True)
    user_id = models.IntegerField(null=True, blank=True)
    username = models.CharField(max_length=255, null=True, blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    query_params = models.JSONField(null=True, blank=True)
    request_id = models.CharField(max_length=255, null=True, blank=True)
    user_agent = models.TextField(null=True, blank=True)  

    # 2. ModelLogger  üçün sahələr
    model_name = models.CharField(max_length=255, null=True, blank=True)
    instance_id = models.CharField(max_length=255, null=True, blank=True) 
    # 3. TaskLogger üçün sahələr
    task_name = models.CharField(max_length=255, null=True, blank=True)
    task_id = models.CharField(max_length=255, null=True, blank=True)

    # 4. ScraperLogger üçün sahələr
    target_site = models.CharField(max_length=255, null=True, blank=True)
    url = models.TextField(null=True, blank=True)

    # Digər bütün spesifik datalar üçün (məs. old_values, new_values, execution_time, status_code)
    extra_data = models.JSONField(null=True, blank=True)

    class Meta:
        ordering = ['-timestamp'] 
        verbose_name = "Log"
        verbose_name_plural = "Logs"
        #app_label = 'tətbiq adı'
        