import json
import os
import time
from django.http import JsonResponse
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from scapy.all import ARP, Ether, srp

# 指向咱们的 JSON 蓄水池
DATA_FILE = os.path.join(settings.BASE_DIR, "devices_data.json")

def get_real_devices():
    """安全读取本地设备数据"""
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return {}
    return {}

@csrf_exempt
def dashboard_data(request):
    """前端仪表盘接口 (瞬间返回)"""
    devices_dict = get_real_devices()
    total = len(devices_dict)
    
    return JsonResponse({
        "status": "success",
        "code": 200,
        "data": {
            "total_devices": total,
            "online_devices": total,
            "alerts": 0,
            "recent_activity": "资产监控引擎运行中"
        }
    })

@csrf_exempt
def device_list(request):
    """前端设备列表接口 (瞬间返回)"""
    devices_dict = get_real_devices()
    device_array = []
    
    for mac, info in devices_dict.items():
        device_array.append({
            "mac_address": mac,
            "ip_address": info.get("ip", "N/A"),
            "hostname": info.get("hostname", "Unknown"),
            "source": info.get("source", "Unknown"),
            "status": info.get("status", "online"),
            "last_seen": info.get("last_seen", "")
        })
        
    return JsonResponse({
        "status": "success", 
        "code": 200,
        "devices": device_array,
        "data": device_array  # 双保险，防止前端取错字段
    })

@csrf_exempt
def scan_network(request):
    """前端点击 '主动扫描' 时触发的 ARP 接口"""
    try:
        target_ip = "192.168.100.0/24"  # 你的 eNSP 终端网段
        print(f"[*] 收到前端请求，正在执行 ARP 扫描: {target_ip}...")
        
        packet = Ether(dst="ff:ff:ff:ff:ff:ff")/ARP(pdst=target_ip)
        # srp 是发包并接收，timeout=3 表示最多等 3 秒
        result = srp(packet, timeout=3, verbose=0)[0]
        
        devices_dict = get_real_devices()
        scanned_devices = []
        scanned_count = 0
        
        for sent, received in result:
            mac = received.hwsrc
            ip = received.psrc
            
            # 更新到 JSON 蓄水池
            devices_dict[mac] = {
                "ip": ip,
                "hostname": "Unknown",
                "source": "ARP 主动扫描",
                "status": "online",
                "last_seen": time.strftime("%Y-%m-%d %H:%M:%S")
            }
            # 记录本次扫到的设备供前端弹窗展示
            scanned_devices.append({"mac": mac, "ip": ip})
            scanned_count += 1
            
        # 存盘
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(devices_dict, f, ensure_ascii=False, indent=4)
            
        return JsonResponse({
            "status": "success", 
            "code": 200, 
            "message": f"ARP扫描完成，发现 {scanned_count} 个设备",
            "data": scanned_devices
        })
        
    except PermissionError:
        print("[-] 权限不足！请以管理员身份运行 Django！")
        return JsonResponse({"status": "error", "code": 500, "message": "权限不足，请以管理员身份运行后端服务！"})
    except Exception as e:
        print(f"[-] 扫描失败: {str(e)}")
        return JsonResponse({"status": "error", "code": 500, "message": f"扫描失败: {str(e)}"})

@csrf_exempt
def simulate_auth_request(request):
    """统一认证接口"""
    return JsonResponse({"status": "success", "code": 200, "message": "认证处理完成"})