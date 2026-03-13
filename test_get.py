import asyncio
from pysnmp.hlapi.v3arch.asyncio import * # 引入最新 7.x 版的异步核心引擎

# ================= 配置区域 =================
TARGET_IP = '192.168.100.254'  
COMMUNITY = 'public'         
PORT = 161
TIMEOUT = 3                  
RETRIES = 2                  
# ============================================

async def test_snmp_get(ip, community, oid):
    print(f"[*] 正在向 {ip} 发送 SNMP Get 请求 (OID: {oid})...")
    
    try:
        # 核心修改 1：使用最新的 get_cmd 语法
        errorIndication, errorStatus, errorIndex, varBinds = await get_cmd(
            SnmpEngine(),
            CommunityData(community, mpModel=1), 
            # 核心修改 2：新版规定 Target 必须用 await .create() 创建
            await UdpTransportTarget.create((ip, PORT), timeout=TIMEOUT, retries=RETRIES),
            ContextData(),
            ObjectType(ObjectIdentity(oid))
        )

        if errorIndication:
            print(f"[!] ❌ 请求失败 (底层/网络不通): {errorIndication}")
        elif errorStatus:
            print(f"[!] ❌ 请求失败 (设备拒绝访问): {errorStatus.prettyPrint()}")
        else:
            print(f"[+] ✅ 成功收到回包！")
            for varBind in varBinds:
                oid_name = varBind[0].prettyPrint()
                oid_value = varBind[1].prettyPrint()
                print(f"    ➡️  {oid_name} = {oid_value}\n")
                
    except Exception as e:
        print(f"[!] ⚠️ 脚本运行发生意外错误: {e}")

async def main():
    print("="*45)
    print("  SNMP 连通性测试脚本启动 (PySNMP 7.x 专属架构)")
    print("="*45)
    
    # 测试 OID 1: 查询设备名称 (sysName)
    await test_snmp_get(TARGET_IP, COMMUNITY, '1.3.6.1.2.1.1.5.0')
    
    # 测试 OID 2: 查询设备系统描述 (sysDescr)
    await test_snmp_get(TARGET_IP, COMMUNITY, '1.3.6.1.2.1.1.1.0')
    
    print("="*45)
    print("测试完毕。")

if __name__ == '__main__':
    asyncio.run(main())