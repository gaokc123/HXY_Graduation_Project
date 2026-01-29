from django.contrib import admin
from .models import Device, Policy, AccessLog, Employee

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('name', 'username', 'department')

@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ('mac_address', 'ip_address', 'hostname', 'status', 'source', 'last_seen')
    
    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
        if change:
            if obj.status == 'quarantine':
                AccessLog.objects.create(type='health_fail', device_mac=obj.mac_address, message=f"管理员手动将设备移入隔离区")
            elif 'owner' in form.changed_data and obj.owner:
                AccessLog.objects.create(type='auth_success', device_mac=obj.mac_address, message=f"已绑定责任人: {obj.owner.name}")

@admin.register(AccessLog)
class LogAdmin(admin.ModelAdmin):
    list_display = ('timestamp', 'type', 'message')
    readonly_fields = ('timestamp',)

admin.site.register(Policy)