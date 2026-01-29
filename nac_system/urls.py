from django.contrib import admin
from django.urls import path
from core.views import (
    dashboard_data, 
    scan_network, 
    snmp_poll, 
    dhcp_listen, 
    simulate_auth_request, 
    auth_device
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/data/', dashboard_data),
    path('api/scan/', scan_network),   # ARP
    path('api/snmp/', snmp_poll),      # SNMP
    path('api/dhcp/', dhcp_listen),    # DHCP
    path('api/simulate_auth/', simulate_auth_request), # 认证模拟
    path('api/auth/', auth_device),    # 简单控制
]