from django.db import models
from django.utils import timezone

# 1. 员工/用户模型
class Employee(models.Model):
    name = models.CharField(max_length=50, verbose_name="姓名")
    username = models.CharField(max_length=50, verbose_name="认证账号", unique=True, default="user")
    password = models.CharField(max_length=50, verbose_name="认证密码", default="123456")
    department = models.CharField(max_length=50, verbose_name="部门")
    job_title = models.CharField(max_length=50, verbose_name="职位")

    def __str__(self):
        return f"{self.name} ({self.department})"

# 2. 策略模型
class Policy(models.Model):
    ACL_CHOICES = [
        ('permit ip any any', '✅ 允许所有流量 (Permit All)'),
        ('deny ip any any', '⛔ 拒绝所有流量 (Deny All)'),
        ('permit tcp any any eq 80', '🌐 仅允许网页浏览 (Web Only)'),
        ('permit vlan 10', '🏢 仅允许访问内部办公网'),
        ('permit vlan 20', '☕ 仅允许访问互联网 (访客模式)'),
        ('permit udp any any eq 53', '🔍 仅允许 DNS 解析'),
    ]

    name = models.CharField(max_length=50, verbose_name="策略名称")
    vlan_id = models.IntegerField(verbose_name="分配VLAN")
    acl_rule = models.CharField(max_length=200,
        verbose_name="访问权限", 
        default="deny all", 
        choices=ACL_CHOICES, # <--- 这一句把文本框变成了下拉菜单
        help_text="选择下发给交换机的 ACL 规则"
    )
    
    def __str__(self):
        return self.name

# 3. 设备模型 (核心)
class Device(models.Model):
    STATUS_CHOICES = [
        ('pending', '待审批'),
        ('active', '在线(已授权)'),
        ('quarantine', '隔离修复中'),
        ('blocked', '已阻断'),
    ]

    SOURCE_CHOICES = [
        ('manual', '手动录入'),
        ('arp', 'ARP扫描 (主动)'),
        ('snmp', 'SNMP轮询 (交换机)'),
        ('dhcp', 'DHCP监听 (被动)'),
    ]

    # 基本信息
    mac_address = models.CharField(max_length=17, unique=True, verbose_name="MAC地址")
    ip_address = models.GenericIPAddressField(null=True, blank=True, verbose_name="IP地址")
    hostname = models.CharField(max_length=100, default="Unknown", verbose_name="主机名")
    
    # 发现来源与物理位置
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='manual', verbose_name="发现方式")
    location = models.CharField(max_length=100, default="未知位置", verbose_name="接入位置(交换机/端口)")

    # 关联信息
    owner = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="责任人")
    policy = models.ForeignKey(Policy, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="应用策略")
    
    # 状态
    is_healthy = models.BooleanField(default=True, verbose_name="健康状态")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="接入状态")
    
    # 时间戳 (自动记录)
    last_seen = models.DateTimeField(auto_now=True, verbose_name="最后在线时间")     # 每次 save() 自动刷新
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="首次发现时间") # 只有创建时写入

    def __str__(self):
        return f"{self.ip_address} ({self.mac_address})"

# 4. 审计日志模型
class AccessLog(models.Model):
    LOG_TYPES = [
        ('auth_success', '认证成功/操作允许'),
        ('auth_fail', '认证失败/拒绝访问'),
        ('health_fail', '健康检查不合规'),
        ('new_device', '新设备发现'),
    ]
    type = models.CharField(max_length=20, choices=LOG_TYPES, verbose_name="日志类型")
    device_mac = models.CharField(max_length=17, verbose_name="关联MAC")
    message = models.CharField(max_length=200, verbose_name="详情")
    timestamp = models.DateTimeField(default=timezone.now, verbose_name="时间")