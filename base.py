import sys
import os
import traceback
import threading
import requests
from datetime import datetime
from django.db import transaction

from .log_db import Logs

class BaseLogger:
    LEVELS = {
        "DEBUG": 10,
        "INFO": 20,
        "SUCCESS": 25,
        "WARNING": 30,
        "ERROR": 40,
        "CRITICAL": 50,
    }

    SENSITIVE_KEYS = [
        "password", "password1", "password2", "token", 
        "access_token", "refresh_token", "authorization", 
        "cookie", "sessionid", "csrfmiddlewaretoken", 
        "otp", "pin", "secret", "api_key"
    ]

    COLORS = {
        "DEBUG": "\033[36m",      # Mavi 
        "INFO": "\033[34m",       # Tünd Mavi
        "SUCCESS": "\033[32m",    # Yaşıl
        "WARNING": "\033[33m",    # Sarı
        "ERROR": "\033[31m",      # Qırmızı
        "CRITICAL": "\033[1;31m", # Tünd Qırmızı
        "RESET": "\033[0m",       # Rəngi sıfırlamaq üçün
    }

    def __init__(self, name, min_level="DEBUG", log_file="app.log"):
        self.name = name
        self._context = {}
        self.min_level_value = self.LEVELS.get(min_level, 10)
        self.log_file = log_file

    def _load_tg_config(self):
        
        base_dir = os.path.dirname(os.path.abspath(__file__))
        config_path = os.path.join(base_dir, "tg_config.txt")

        config_data = {
            "LEVEL": "ERROR",
            "TG_TOKEN": None,
            "TG_CHAT_ID": None
        }

        try:
            with open(config_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and "=" in line:
                        key, val = line.split("=", 1)
                        key = key.strip().upper()
                        val = val.strip()
                        
                        if val.upper() == "NONE":
                            val = None
                            
                        config_data[key] = val
        except Exception:
            pass

        return config_data

    def _send_telegram(self, text, token, chat_id):
        
        if not token or not chat_id:
            return

        def send():
            url = f"https://api.telegram.org/bot{token}/sendMessage"
            payload = {
                "chat_id": chat_id,
                "text": f"<b>[{self.name}] Sistem Mesajı</b>\n\n<pre>{text}</pre>",
                "parse_mode": "HTML"
            }
            try:
                requests.post(url, data=payload, timeout=5)
            except Exception:
                pass


        threading.Thread(target=send, daemon=True).start()

    def _log(self, level_name, message, **kwargs):
        level_value = self.LEVELS[level_name]

        if level_value < self.min_level_value:
            return 

        time_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        color = self.COLORS.get(level_name, "")
        reset = self.COLORS["RESET"]
        colored_level = f"{color}[{level_name}]{reset}"
        
        clean_txt = f"[{time_str}] [{level_name}] [{self.name}] {message}"
        main_txt = f"[{time_str}] {colored_level} [{self.name}] {message}"

        combined_data = {**self._context, **kwargs}

        if combined_data:
            masked_data = self._mask_data(combined_data)
            extra = " | ".join(f"{k}={v}" for k, v in masked_data.items())
            main_txt = f"{main_txt} | {extra}"
            clean_txt = f"{clean_txt} | {extra}"

        main_txt += "\n"
        clean_txt += "\n"
        
        critics = ["WARNING", "ERROR", "CRITICAL"]

        with open(self.log_file, "a", encoding="utf-8") as file:
            file.write(clean_txt)

        if level_name in critics:
            sys.stderr.write(main_txt)
        else:
            sys.stdout.write(main_txt)

        
        tg_config = self._load_tg_config()
        tg_min_level_name = tg_config.get("LEVEL", "ERROR")
        tg_min_level_val = self.LEVELS.get(tg_min_level_name, 40)

        
        if level_value >= tg_min_level_val:
            self._send_telegram(
                clean_txt.strip(), 
                token=tg_config.get("TG_TOKEN"), 
                chat_id=tg_config.get("TG_CHAT_ID")
            )



        def save_to_db():
            try:
                Logs.objects.create(
                    level_name=level_name,
                    logger_name=self.name,
                    message=message,
                    
                    # View & Security konteksti
                    method=self._context.get("method"),
                    path=self._context.get("path"),
                    user=str(self._context.get("user")) if self._context.get("user") else None,
                    user_id=self._context.get("user_id"),
                    username=self._context.get("username"),
                    ip_address=self._context.get("ip_address"),
                    query_params=self._context.get("query_params"),
                    request_id=self._context.get("request_id"),
                    user_agent=self._context.get("user_agent"),
                    
                    # Model konteksti
                    model_name=self._context.get("model_name"),
                    instance_id=self._context.get("instance_id") or self._context.get("model_instance"),
                    
                    # Task konteksti
                    task_name=self._context.get("task_name"),
                    task_id=self._context.get("task_id"),
                    
                    # Scraper konteksti
                    target_site=self._context.get("target_site"),
                    url=self._context.get("url") or kwargs.get("url"), 
                    
                    # Yerdə qalan hər şey extra_data-ya gedir
                    extra_data=kwargs
                )
            except Exception as e:
                pass

        threading.Thread(target=save_to_db, daemon=True).start()

        

    def info(self, message, **kwargs):
        self._log("INFO", message, **kwargs)

    def debug(self, message, **kwargs):
        self._log("DEBUG", message, **kwargs)

    def success(self, message, **kwargs):
        self._log("SUCCESS", message, **kwargs)

    def warning(self, message, **kwargs):
        self._log("WARNING", message, **kwargs)

    def error(self, message, **kwargs):
        self._log("ERROR", message, **kwargs)

    def critical(self, message, **kwargs):
        self._log("CRITICAL", message, **kwargs)

    def bind(self, **kwargs):
        self._context.update(kwargs)

    def _mask_data(self, data):
        if not isinstance(data, dict):
            return data
        else:
            masked_dict = {}
            for key, value in data.items():
                if key.lower() in self.SENSITIVE_KEYS:
                    masked_dict[key] = "***"
                elif isinstance(value, dict):
                    masked_dict[key] = self._mask_data(value)
                else:
                    masked_dict[key] = value
            return masked_dict 

    def exception(self, message, exc=None, **kwargs):
        if exc:
            kwargs["exception"] = str(exc)
        
        tb_str = traceback.format_exc()
        if tb_str and tb_str.strip() != "NoneType: None":
            kwargs["traceback"] = tb_str.strip()

        self.error(message, **kwargs)