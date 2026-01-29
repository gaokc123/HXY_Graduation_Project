import os
import re
import json
import random
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Device, Policy, AccessLog, Employee

# --- 1. ARP 真实扫描 (支持首次/最后上线时间记录) ---
def scan_network(request):
    # 执行 ARP 命令 (Windows环境)
    arp_output = os.popen('arp -a').read()
    
    found_count = 0
    new_mac_list = []
    
    # 正则匹配 Windows ARP 输出格式
    entries = re.findall(r'(\d+\.\d+\.\d+\.\d+)\s+([a-fA-F0-9-]{17})', arp_output)
    
    for ip, mac in entries:
        formatted_mac = mac.replace('-', ':').upper()
        if ip.endswith('.255'): continue 

        # 尝试查找或创建
        device, created = Device.objects.get_or_create(
            mac_address=formatted_mac,
            defaults={
                'ip_address': ip,
                'hostname': "Detected-PC",
                'source': 'arp',
                'location': 'Local LAN', # ARP 无法扫到端口，给个默认值
                'status': 'pending',
                'is_healthy': True
            }
        )
        
        if created:
            found_count += 1
            new_mac_list.append(formatted_mac)
            AccessLog.objects.create(type='new_device', device_mac=formatted_mac, message=f"ARP探针首次发现新设备: {ip}")
        else:
            # ⭐ 关键点：如果是老设备，更新IP，并触发保存以更新 last_seen
            device.ip_address = ip
            device.save() # 这行代码会让 last_seen 字段自动更新为当前时间
            
    if found_count > 0:
        return JsonResponse({"msg": f"扫描完成，发现 {found_count} 台新设备", "status": "success"})
    else:
        return JsonResponse({"msg": "扫描完成，当前ARP缓存无新设备 (已刷新活跃时间)", "status": "no_change"})

# --- 2. SNMP 交换机轮询模拟 (支持记录端口位置) ---
def snmp_poll(request):
    # 模拟读出的打印机数据
    snmp_mac = "00:80:77:A1:B2:C3" # HP 打印机前缀
    snmp_ip = f"192.168.1.{random.randint(200, 240)}"
    switch_port = f"Core-Switch-01 [Gi0/{random.randint(1, 48)}]" # 随机端口
    
    device, created = Device.objects.get_or_create(
        mac_address=snmp_mac,
        defaults={
            'ip_address': snmp_ip,
            'hostname': "HP-LaserJet-Printer",
            'source': 'snmp',
            'location': switch_port,
            'status': 'active',
            'is_healthy': True
        }
    )
    
    if not created:
        # 更新位置信息，并触发最后上线时间更新
        if device.location != switch_port:
             AccessLog.objects.create(type='auth_success', device_mac=snmp_mac, message=f"资产位置变更: {device.location} -> {switch_port}")
        device.location = switch_port
        device.ip_address = snmp_ip
        device.source = 'snmp'
        device.save()
        return JsonResponse({"msg": f"资产更新: 设备位于端口 {switch_port}", "mac": snmp_mac})
    
    AccessLog.objects.create(type='new_device', device_mac=snmp_mac, message=f"SNMP发现打印机，端口: {switch_port}")
    return JsonResponse({"msg": "SNMP轮询发现新资产", "mac": snmp_mac})

# --- 3. DHCP 监听模拟 ---
def dhcp_listen(request):
    dhcp_mac = f"AA:BB:CC:DD:EE:{random.randint(10,99)}"
    device, created = Device.objects.get_or_create(
        mac_address=dhcp_mac,
        defaults={
            'ip_address': '0.0.0.0', 
            'hostname': "Guest-iPad-Air",
            'source': 'dhcp',
            'location': "Wi-Fi-AP-Lobby",
            'status': 'pending',
            'is_healthy': True
        }
    )
    if created:
        AccessLog.objects.create(type='new_device', device_mac=dhcp_mac, message="DHCP Listener 捕获指纹 (iOS)")
        return JsonResponse({"msg": "捕获 DHCP Request 包", "mac": dhcp_mac})
    return JsonResponse({"msg": "监听中..."})

# --- 4. 统一认证接口 (802.1x/Portal/MAB) ---
@csrf_exempt
def simulate_auth_request(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        auth_type = data.get('type')
        mac = data.get('mac')
        
        # 预查设备
        device = Device.objects.filter(mac_address=mac).first()
        if not device:
            return JsonResponse({"result": "deny", "msg": "非法设备MAC，请先接入网络"})

        # MAC 旁路认证
        if auth_type == 'mac':
            # 逻辑A：按设备名（兼容之前的逻辑，自动放行打印机）
            is_iot_device = "Printer" in device.hostname or "IoT" in device.hostname
            
            # 逻辑B：按策略控制（新功能！）
            # 只要管理员给设备分配的策略名字里包含 "白名单" 或 "White"，就放行
            has_whitelist_policy = False
            if device.policy:  # 确保已经分配了策略
                policy_name = device.policy.name.lower() # 转小写方便比对
                if "white" in policy_name or "白名单" in policy_name or "特权" in policy_name:
                    has_whitelist_policy = True

            # 最终判定：满足任一条件即可通过
            if is_iot_device or has_whitelist_policy:
                # 认证通过的操作
                device.status = 'active'
                device.save()
                
                # 区分一下日志消息，让人看出来是怎么通过的
                if has_whitelist_policy:
                    log_msg = f"MAC旁路认证通过 (匹配策略: {device.policy.name})"
                    vlan = device.policy.vlan_id # 使用策略里配置的 VLAN
                else:
                    log_msg = "MAC旁路认证通过 (IoT设备自动识别)"
                    vlan = 30 # IoT 默认 VLAN

                AccessLog.objects.create(type='auth_success', device_mac=mac, message=log_msg)
                return JsonResponse({"result": "accept", "msg": log_msg, "vlan": vlan})
            
            else:
                return JsonResponse({"result": "deny", "msg": "认证拒绝：设备未绑定白名单策略"})

        # 用户认证 (Portal / 802.1x)
        username = data.get('username')
        password = data.get('password')
        user = Employee.objects.filter(username=username, password=password).first()
        
        if user:
            device.owner = user
            device.status = 'active'
            device.save() # 关联并刷新时间
            vlan = 10 if user.department == "技术部" else 20
            msg = f"{auth_type} 认证成功: {user.name}"
            AccessLog.objects.create(type='auth_success', device_mac=mac, message=msg)
            return JsonResponse({"result": "accept", "msg": msg, "vlan": vlan})
        
        AccessLog.objects.create(type='auth_fail', device_mac=mac, message=f"{auth_type} 账号密码错误")
        return JsonResponse({"result": "deny", "msg": "账号密码错误"})
    return JsonResponse({})

# --- 5. 大屏数据 ---
def dashboard_data(request):
    stats = {
        "total": Device.objects.count(),
        "quarantined": Device.objects.filter(status='quarantine').count(),
        "online": Device.objects.filter(status='active').count()
    }
    # 增加 source, location, last_seen 等字段输出
    devices = list(Device.objects.all().values(
        'mac_address', 'ip_address', 'status', 'is_healthy', 'hostname', 
        'source', 'location', 'last_seen',
        'owner__name', 'owner__department'
    ).order_by('-last_seen')[:10])
    
    logs = list(AccessLog.objects.order_by('-timestamp').values('type', 'message', 'timestamp')[:8])
    return JsonResponse({"stats": stats, "devices": devices, "logs": logs})

# --- 6. 简单的隔离操作 ---
@csrf_exempt
def auth_device(request):
    # 此处省略简单的修改逻辑，与之前一致，仅做备用
    pass