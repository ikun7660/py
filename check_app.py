import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'travel.settings')
django.setup()

from django.apps import apps

print("已注册的应用:")
for app_config in apps.get_app_configs():
    print(f" - {app_config.name} ({app_config.verbose_name})")

print("\n检查'app'应用是否已注册:")
print(f" - 'app' in installed_apps: {'app' in [app.name for app in apps.get_app_configs()]}") 