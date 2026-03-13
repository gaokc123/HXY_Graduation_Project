from scapy.all import *
import time

def handle_dhcp(packet):
    if packet.haslayer(DHCP):
        op = packet[DHCP].options[0][1]
        if op in [3, 5]: # 3是Request, 5是Ack
            mac = packet[Ether].src
            # 提取分配的 IP 地址 (从 BOOTP 层的 yiaddr 获取)
            assigned_ip = packet[BOOTP].yiaddr
            
            # 过滤掉 0.0.0.0 的无效信息，只抓取成功的分配
            if assigned_ip and assigned_ip != "0.0.0.0":
                print(f"\n[+] 📢 发现终端上线!")
                print(f"    - 终端 MAC: {mac}")
                print(f"    - 分配 IP : {assigned_ip}")
                print(f"    - 时间    : {time.strftime('%H:%M:%S')}")
def start_monitor():
    print(f"[*] 毕设监控：正在全网卡扫描 DHCP 广播...")
    # 这里不指定 iface，或者你把刚才确认的网卡名填在 iface="" 里
    # 将 iface 替换为你刚才查到的名字或索引
    sniff(iface="VMware Network Adapter VMnet8", filter="udp and (port 67 or 68)", prn=handle_dhcp, store=0)

if __name__ == "__main__":
    start_monitor()