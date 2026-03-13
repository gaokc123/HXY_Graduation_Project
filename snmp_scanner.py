import asyncio
from pysnmp.hlapi.v3arch.asyncio import *

# ================= 配置区域 =================
TARGET_IP = '192.168.100.254'
COMMUNITY = 'public'
# ============================================

async def scan_switch_arp():
    print(f"=============================================")
    print(f"      终端准入控制 - 自动化扫描系统")
    print(f"=============================================")
    print(f"[*] 正在从核心交换机 {TARGET_IP} 获取 ARP 物理映射表...")
    
    # 华为标准 ARP OID 前缀
    arp_oid_branch = '1.3.6.1.2.1.4.22.1.2'
    current_obj = ObjectType(ObjectIdentity(arp_oid_branch))
    
    engine = SnmpEngine()
    auth = CommunityData(COMMUNITY, mpModel=1)
    target = await UdpTransportTarget.create((TARGET_IP, 161), timeout=4, retries=2)
    
    found_count = 0
    try:
        while True:
            errorIndication, errorStatus, errorIndex, varBinds = await next_cmd(
                engine, auth, target, ContextData(), current_obj
            )

            if errorIndication or errorStatus: break
            
            varBind = varBinds[0]
            oid_str = varBind[0].prettyPrint()
            val = varBind[1]

            # 🛡️ 边界检查：确保还在分支内
            if arp_oid_branch not in oid_str and '4.22.1.2' not in oid_str:
                break

            # 只要是 6 字节二进制流，就一定是 MAC
            if hasattr(val, 'asOctets') and len(val.asOctets()) == 6:
                mac_hex = ':'.join([f'{b:02x}' for b in val.asOctets()])
                
                # 🛠️ 通用解析：直接取 OID 字符串最后的 4 个数字段作为 IP
                # 这种方法对所有华为 eNSP 设备都通用
                temp_parts = oid_str.replace('SNMPv2-SMI::mib-2.4.22.1.2.', '').split('.')
                detected_ip = ".".join(temp_parts[-4:])
                
                # 过滤掉全 0 的无效数据，只显示真实终端
                if '0.0.0.0' not in detected_ip:
                    print(f"    [+] 🎯 发现捕获点: IP = {detected_ip:<15} | MAC = {mac_hex}")
                    found_count += 1

            current_obj = varBind

        if found_count == 0:
            print("    [-] ⚠️ 遍历完成，但未能识别到符合格式的数据条目。")
        else:
            print(f"\n[*] 扫描完成，共计发现 {found_count} 台活跃设备。")

    except Exception as e:
        print(f"[!] 脚本运行异常: {e}")

if __name__ == '__main__':
    asyncio.run(scan_switch_arp())