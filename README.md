
```markdown
# Django Advanced Custom Logging Module

Bu modul Django layihələri üçün mərkəzləşdirilmiş, asinxron işləyən və genişləndirilə bilən (reusable) loqlama sistemidir. Standart loglama alətlərindən fərqli olaraq, həm terminala rəngli çıxış verir, həm fayla yazır, həm məlumat bazasına (DB) qeyd edir, həm də kritik xətaları anında Telegram vasitəsilə adminə bildirir.

## 🎯 Modulun Məqsədi
- **İzləniləbilirlik:** HTTP sorğularını, verilənlər bazasındakı CRUD əməliyyatlarını, arxa plan (Celery) tapşırıqlarını, veb scraping proseslərini və təhlükəsizlik xəbərdarlıqlarını vahid bir strukturda cəmləmək.
- **Təhlükəsizlik:** Parol, token və API açarları kimi həssas məlumatları avtomatik maskalamaq (gizlətmək).
- **Performans:** Logların DB-yə yazılması və Telegram-a göndərilməsi proseslərini asinxron (Threading) icra edərək əsas istifadəçi sorğularını ləngitməmək.

---

## 🚀 Qovluğun Layihəyə Əlavə Edilməsi



1. Bu modulun olduğu qovluğu layihənizdə hər hansı bir app-in daxilinə (məsələn, `core` və ya `properties`) əlavə edin.

!!! Əgər qovluğu hər hansı bir app in daxilinə deyil birbaşa proyektinizin qovluğuna əlavə etsəniz,log_db.py faylında app_label yazısını comment-dən çıxarmağı unutmayın !!!

2. tg_config.txt faylında öz ID-nizi qeyd edin.Həmçinin telegram hesabınza göndərilməsini istədiyiniz minimum levelli loq adını da daxil edin.(Bu faylı .gitignore-a əlavə etməyiniz təhlükəsizlik baxımından daha etibarlıdr).
3. Modulun içindəki məlumat bazası cədvəlini yaratmaq üçün miqrasiyaları icra edin:
   
   python manage.py makemigrations
   python manage.py migrate

```

---

## 📊 Log Səviyyələrinin İzahı

Sistem 6 fərqli log səviyyəsini dəstəkləyir. Təyin olunan `min_level` dəyərindən aşağı olan loglar qeydə alınmır.

* **DEBUG (10):** Tərtibat və test mərhələsində istifadə olunan ən xırda detallar.
* **INFO (20):** Sistemin normal gedişatı haqqında məlumatlar (məs. "Səhifə açıldı", "Tapşırıq başladı").
* **SUCCESS (25):** Prosesin uğurla tamamlandığını bildirən yaşıl mesajlar.
* **WARNING (30):** Xəta deyil, amma diqqət tələb edən hallar (məs. "İstifadəçi bloka düşdü", "Şifrə səhvdir").
* **ERROR (40):** Sistemdə baş verən kod və ya məntiq xətaları. (Avtomatik Telegram-a göndərilir).
* **CRITICAL (50):** Sistemin çökməsinə səbəb olan təcili müdaxilə tələb edən xətalar.

---

## 🔒 Həssas Məlumatların Gizlədilməsi (Masking)

Log moduluna göndərilən hər hansı bir `dict` daxilində konfidensial məlumatlar varsa (məsələn: `password`, `token`, `sessionid`, `api_key`), sistem onları avtomatik olaraq `***` ilə əvəz edir.

*Nümunə:*

```python
logger = BaseLogger(name="auth")
data = {"username": "admin", "password": "supersecretpassword"}
logger.info("Giriş cəhdi", **data)
# Çıxış: [INFO] [auth] Giriş cəhdi | username=admin | password=***

```

---

## 🚨 Exception (Xəta) İzləmə Nümunəsi

Sistem xətaları tam *Traceback* (xətanın baş verdiyi sətir və ardıcıllıq) ilə birlikdə bazaya və log faylına yazır.

```python
from custom_logger import BaseLogger

logger = BaseLogger(name="payment_service")

try:
    result = 10 / 0
except Exception as e:
    logger.exception("Ödəniş zamanı riyazi xəta baş verdi", exc=e, user_id=15)

```

---

## 🛠 İstifade Nümunələri

### 1. BaseLogger İstifade Nümunəsi

Ən sadə, ümumi məqsədli loqlama üçün.

```python
from custom_logger import BaseLogger

logger = BaseLogger(name="general_ops", min_level="INFO")
logger.success("Sistem uğurla başladıldı", version="1.2.0")

```

### 2. ViewLogger - Function-Based View (FBV) Nümunəsi

İstifadəçinin HTTP sorğularını izləmək üçün idealdir. Request ID, IP və User avtomatik çəkilir.

```python
from rest_framework.response import Response
from rest_framework.decorators import api_view
from custom_logger import ViewLogger

@api_view(['GET'])
def property_list(request):
    logger = ViewLogger.from_request(request, view_name="property_list")
    logger.request_started()
    
    try:
        # Kod məntiqiniz...
        logger.message("Elanlar bazadan çəkildi", count=50)
        logger.request_finished(status_code=200)
        return Response({"status": "success"})
    except Exception as e:
        logger.request_error("Elanları gətirərkən xəta", exception=e)
        return Response({"status": "error"}, status=500)

```

### 3. ViewLogger - Class-Based View (CBV) Nümunəsi

```python
from rest_framework.views import APIView
from rest_framework.response import Response
from custom_logger import ViewLogger

class CreatePropertyAPI(APIView):
    def post(self, request):
        logger = ViewLogger.from_request(request, view_name="create_property")
        logger.request_started()
        
        data = request.data
        if not data.get("title"):
            logger.validation_error("Başlıq göndərilməyib", input_data=data)
            return Response({"error": "Bad Request"}, status=400)
            
        logger.request_finished(status_code=201)
        return Response({"status": "Created"}, status=201)

```

### 4. ModelLogger (Audit) Nümunəsi

Verilənlər bazasındakı dəyişiklikləri Django Signals vasitəsilə izləmək üçün.

```python
from django.db.models.signals import pre_save
from django.dispatch import receiver
from .models import Property
from custom_logger import ModelLogger

@receiver(pre_save, sender=Property)
def log_property_update(sender, instance, **kwargs):
    if instance.pk:
        old_instance = Property.objects.get(pk=instance.pk)
        
        logger = ModelLogger.from_model(
            model_name="Property", 
            model_instance=str(instance.pk)
        )
        
        # Məlumat dəyişikliklərini çıxarırıq (Köhnə və Yeni)
        old_data = {"price": old_instance.price, "status": old_instance.status}
        new_data = {"price": instance.price, "status": instance.status}
        
        logger.record_updated(old_values=old_data, new_values=new_data)

```

### 5. TaskLogger Nümunəsi (Celery)

Arxa plan proseslərinin (məs. toplu e-poçt göndərimi) addımlarını izləmək üçün.

```python
from celery import shared_task
from custom_logger import TaskLogger
import time

@shared_task(bind=True)
def process_images_task(self):
    logger = TaskLogger.from_task(task_name="ProcessImages", task_id=self.request.id)
    logger.task_started()
    
    try:
        start_time = time.time()
        # İcra prosesi...
        exec_time = time.time() - start_time
        logger.task_finished(execution_time=exec_time, result="15 şəkil emal edildi")
    except Exception as e:
        logger.task_failed(exception=e)

```

### 6. ScraperLogger Nümunəsi

Xarici saytlardan məlumat çəkərkən yaranan xətaları, bloklanmaları və parse xətalarını izləmək üçün.

```python
from custom_logger import ScraperLogger
import requests

def scrape_bina_az():
    logger = ScraperLogger.from_service(target_site="bina.az", scraper_name="BinaParser")
    logger.scraping_started(url="[https://bina.az/items](https://bina.az/items)")
    
    response = requests.get("[https://bina.az/items](https://bina.az/items)")
    
    if response.status_code in [403, 429]:
        logger.block_detected(status_code=response.status_code, url=response.url)
        return
        
    logger.item_extracted(item_id="105432")
    logger.scraping_finished(total_items=1)

```

### 7. SecurityLogger Nümunəsi

İcazəsiz girişləri və şübhəli IP hərəkətlərini qeydə almaq üçün.

```python
from custom_logger import SecurityLogger

def custom_login_view(request):
    logger = SecurityLogger.from_security(request=request)
    username = request.POST.get("username")
    
    # check_password_failed() sadəcə nümunə funksiyadır
    if check_password_failed():
        logger.login_failed(username=username)
        logger.suspicious_activity(reason="Eyni IP-dən ardıcıl 5 səhv giriş")
    else:
        logger.login_success(username=username)

```

