from scapy.all import ARP, Ether, srp
from .models import Device, DashboardLog

def scan_local_network(ip_range="0.0.0.0/24"): # 注意：根据你家/学校的网段改，比如 192.168.196.0/24
    print(f"开始扫描网段: {ip_range}")
    # 发送ARP广播
    arp = ARP(pdst=ip_range)
    ether = Ether(dst="ff:ff:ff:ff:ff:ff")
    packet = ether/arp
    result = srp(packet, timeout=3, verbose=0)[0]

    for sent, received in result:
        # 如果数据库里没有这个MAC，就新建并报警
        dev, created = Device.objects.get_or_create(
            mac_address=received.hwsrc,
            defaults={'ip_address': received.psrc, 'auth_state': 'unauthorized'}
        )
        if created:
            DashboardLog.objects.create(
                type='warn', 
                msg=f"发现新设备接入! IP: {received.psrc} MAC: {received.hwsrc}"
            )
        else:
            dev.ip_address = received.psrc # 更新IP
            dev.save()