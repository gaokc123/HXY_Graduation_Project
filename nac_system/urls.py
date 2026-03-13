from django.contrib import admin
from django.urls import path
from core.views import (
    dashboard_data,
    device_list,
    simulate_auth_request,
    scan_network  # 记得把主动扫描加进来
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/data/', dashboard_data, name='dashboard'),
    path('api/devices/', device_list, name='device_list'),
    path('api/auth/', simulate_auth_request, name='auth'),
    path('api/scan/', scan_network, name='scan_network'), 
]