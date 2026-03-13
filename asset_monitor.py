import json
import time
import os
from scapy.all import *

DATA_FILE = "devices_data.json"
discovered_devices = {}

def save_data():
    """将发现的设备写入 JSON 文件，供 Django 读取"""
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(discovered_devices, f, ensure_ascii=False, indent=4)
    print(f"[*] 数据已更新至 {DATA_FILE}，当前在线设备数: {len(discovered_devices)}")

def handle_dhcp(packet):
    """处理 DHCP 包，提取 MAC 和 IP"""
    if packet.haslayer(DHCP):
        op = packet[DHCP].options[0][1]
        if op in [3, 5]:  # Request 或 Ack
            mac = packet[Ether].src
            assigned_ip = packet[BOOTP].yiaddr
            hostname = next((opt[1].decode('utf-8', 'ignore') for opt in packet[DHCP].options if opt[0] == 'hostname'), "Unknown")
            
            if assigned_ip and assigned_ip != "0.0.0.0":
                discovered_devices[mac] = {
                    "ip": assigned_ip,
                    "hostname": hostname,
                    "source": "DHCP 被动监听",
                    "status": "online",
                    "last_seen": time.strftime("%Y-%m-%d %H:%M:%S")
                }
                save_data()

def run_snmp_poll():
    """运行 SNMP 轮询"""
    print("[*] 正在执行 SNMP 轮询...")
    try:
        # ========================================================
        # 👇👇👇 把你之前写好的 PySNMP 核心逻辑直接粘贴到这里 👇👇👇
        # ========================================================
        
        # 假设你的代码跑完，拿到了具体的 mac 和 ip：
        # mac_from_snmp = "00:E0:FC:..."  # 替换成你真实的变量名
        # ip_from_snmp = "192.168.100.254" # 替换成你真实的变量名
        
        # if mac_from_snmp and ip_from_snmp:
        #     discovered_devices[mac_from_snmp] = {
        #         "ip": ip_from_snmp,
        #         "hostname": "Switch",
        #         "source": "SNMP 轮询",
        #         "status": "online",
        #         "last_seen": time.strftime("%Y-%m-%d %H:%M:%S")
        #     }
        #     save_data()
        
        # ========================================================
        # 👆👆👆 SNMP 逻辑结束 👆👆👆
        # ========================================================
        pass 
    except Exception as e:
        print(f"[-] SNMP 轮询出错: {e}")

if __name__ == "__main__":
    print("🚀 资产监控后台引擎已启动... (按 Ctrl+C 停止)")
    
    # 如果文件不存在，先建个空的，防止前端报错
    if not os.path.exists(DATA_FILE):
        save_data()
        
    while True:
        try:
            # 1. 执行一次 SNMP 轮询
            run_snmp_poll()
            
            # 2. 监听 DHCP 广播 (每次 10 秒，精准绑定你的 VMnet8 网卡)
            print("[*] 正在监听 DHCP 广播 (10秒)...")
            sniff(iface="VMware Network Adapter VMnet8", filter="udp and (port 67 or 68)", prn=handle_dhcp, timeout=10, store=0)
            
        except KeyboardInterrupt:
            print("\n监控已停止。")
            break
        except Exception as e:
            print(f"[-] 发生错误: {e}")
            time.sleep(5)