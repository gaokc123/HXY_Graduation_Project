import React, { useState, useEffect } from 'react';
import { Shield, ShieldAlert, Wifi, Activity, Search, Lock, User, CheckCircle, Zap } from 'lucide-react';

export default function BigScreenDashboard() {
  const [stats, setStats] = useState({ total: 0, quarantined: 0, online: 0 });
  const [devices, setDevices] = useState([]);
  const [logs, setLogs] = useState([]);

  // 通用API请求函数
  const fetchData = async () => {
    try {
      const res = await fetch('http://127.0.0.1:8000/api/data/');
      const data = await res.json();
      setStats(data.stats || { total: 0 });
      setDevices(data.devices || []);
      setLogs(data.logs || []);
    } catch (e) { console.error("API Error", e); }
  };

  // 三大核心功能按钮事件
  const triggerApi = async (url, alertMsg) => {
    try {
      const res = await fetch(url);
      const data = await res.json();
      alert(`${data.msg}\n结果: ${data.status || 'OK'}`);
      fetchData();
    } catch (e) { alert("请求失败"); }
  };

  // 认证模拟函数
  const runAuth = async (type) => {
    const mac = document.getElementById('auth_mac').value;
    const user = document.getElementById('auth_user').value;
    const pass = document.getElementById('auth_pass').value;
    
    if(!mac) return alert("请输入MAC地址");

    const res = await fetch('http://127.0.0.1:8000/api/simulate_auth/', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ type, mac, username: user, password: pass })
    });
    const data = await res.json();
    alert(`认证: ${data.result === 'accept'?'成功':'失败'}\n${data.msg}\n${data.vlan ? '分配VLAN: '+data.vlan : ''}`);
    fetchData();
  }

  // 页面自动刷新
  useEffect(() => {
    fetchData();
    const interval = setInterval(fetchData, 3000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="min-h-screen bg-slate-900 text-white p-6 font-sans">
      {/* 1. 顶部标题栏 */}
      <header className="mb-8 border-b border-slate-700 pb-4">
        <h1 className="text-3xl font-bold text-blue-400 flex items-center gap-2">
          <Shield size={32}/> 企业级网络准入控制系统 (NAC)
        </h1>
        <p className="text-slate-400 mt-2 text-sm ml-10">基于 Python/Django 与 React 的网络全生命周期管理</p>
      </header>

      {/* 2. 控制台按钮 (发现模块) */}
      <div className="flex gap-4 mb-6">
        <button onClick={() => triggerApi('http://127.0.0.1:8000/api/scan/', '开始ARP扫描')} 
          className="bg-blue-700 hover:bg-blue-600 px-4 py-2 rounded flex items-center gap-2 border border-blue-500 shadow-lg shadow-blue-900/50">
          <Search size={18}/> ARP 主动扫描
        </button>
        <button onClick={() => triggerApi('http://127.0.0.1:8000/api/snmp/', 'SNMP查询中')} 
          className="bg-purple-700 hover:bg-purple-600 px-4 py-2 rounded flex items-center gap-2 border border-purple-500 shadow-lg shadow-purple-900/50">
          <Activity size={18}/> SNMP 交换机轮询
        </button>
        <button onClick={() => triggerApi('http://127.0.0.1:8000/api/dhcp/', '正在监听')} 
          className="bg-orange-700 hover:bg-orange-600 px-4 py-2 rounded flex items-center gap-2 border border-orange-500 animate-pulse">
          <Wifi size={18}/> DHCP 被动监听
        </button>
      </div>

      {/* 3. 统计卡片 */}
      <div className="grid grid-cols-3 gap-6 mb-8">
        <StatCard title="网络资产总数" value={stats.total} color="blue" />
        <StatCard title="合规在线设备" value={stats.online} color="green" />
        <StatCard title="风险/隔离设备" value={stats.quarantined} color="red" />
      </div>

      <div className="grid grid-cols-12 gap-6 h-[550px]">
        {/* 4. 左侧：资产列表表格 */}
        <div className="col-span-8 bg-slate-800 rounded-xl border border-slate-700 flex flex-col overflow-hidden">
          <div className="p-4 bg-slate-800 border-b border-slate-700 font-bold flex gap-2">
            <User size={20} className="text-blue-300"/> 接入终端与关联用户
          </div>
          <div className="flex-1 overflow-y-auto">
            <table className="w-full text-left text-sm text-slate-300">
              <thead className="bg-slate-700 sticky top-0">
                <tr>
                  <th className="p-3">MAC / 主机名</th>
                  <th>IP地址 / 接入位置</th>
                  <th>发现源</th>
                  <th>责任人 (802.1X/Portal)</th>
                  <th>最后活跃时间</th>
                  <th>状态</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-700">
                {devices.map((dev, i) => (
                  <tr key={i} className="hover:bg-slate-700/50">
                    <td className="p-3">
                      <div className="font-mono font-bold text-white">{dev.mac_address}</div>
                      <div className="text-xs text-slate-500">{dev.hostname}</div>
                    </td>
                    <td>
                      <div>{dev.ip_address}</div>
                      <div className="text-xs text-purple-300">📍 {dev.location}</div>
                    </td>
                    <td>
                      <span className={`px-2 py-0.5 rounded text-xs border ${
                        dev.source === 'arp' ? 'border-blue-500 text-blue-400' :
                        dev.source === 'snmp' ? 'border-purple-500 text-purple-400' : 'border-orange-500 text-orange-400'
                      }`}>
                        {dev.source.toUpperCase()}
                      </span>
                    </td>
                    <td>
                       {dev.owner__name ? 
                         <span className="text-green-300 font-bold">{dev.owner__name} <span className="text-xs font-normal">/{dev.owner__department}</span></span> 
                         : <span className="text-slate-600 italic">-- 未绑定 --</span>}
                    </td>
                    <td>{new Date(dev.last_seen).toLocaleTimeString()}</td>
                    <td>
                      {dev.status === 'quarantine' ? 
                        <span className="text-red-400 flex items-center gap-1 font-bold"><ShieldAlert size={14}/> 隔离</span> :
                        <span className="text-green-400 flex items-center gap-1"><CheckCircle size={14}/> 正常</span>
                      }
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* 5. 右侧：功能面板 + 日志 */}
        <div className="col-span-4 flex flex-col gap-6">
          
          {/* 日志栏 */}
          <div className="bg-slate-800 rounded-xl border border-slate-700 h-[260px] flex flex-col overflow-hidden">
             <div className="p-3 bg-slate-800 border-b border-slate-700 font-bold text-yellow-100 flex gap-2">
               <Lock size={18}/> 实时审计日志
             </div>
             <div className="flex-1 overflow-y-auto p-2 space-y-2">
                {logs.map((log, i) => (
                  <div key={i} className="text-xs bg-slate-900/60 p-2 rounded border-l-2 border-slate-600">
                    <div className="flex justify-between text-slate-500 mb-1">
                      <span>{new Date(log.timestamp).toLocaleTimeString()}</span>
                      <span className="uppercase font-mono">{log.type.split('_')[1] || log.type}</span>
                    </div>
                    <span className={log.type.includes('fail')?'text-red-400':'text-slate-300'}>{log.message}</span>
                  </div>
                ))}
             </div>
          </div>

          {/* 认证终端 */}
          <div className="bg-slate-800 rounded-xl border border-slate-700 p-4 flex-1">
             <div className="font-bold mb-2 flex items-center gap-2 text-green-300"><Shield size={18}/> 认证终端</div>
             <div className="space-y-2">
               <input id="auth_mac" placeholder="MAC地址" className="w-full bg-slate-900 border border-slate-600 rounded px-3 py-1 text-sm"/>
               <div className="flex gap-2">
                  <input id="auth_user" placeholder="User" className="w-1/2 bg-slate-900 border border-slate-600 rounded px-3 py-1 text-sm"/>
                  <input id="auth_pass" type="password" placeholder="Pass" className="w-1/2 bg-slate-900 border border-slate-600 rounded px-3 py-1 text-sm"/>
               </div>
               <div className="grid grid-cols-2 gap-2 mt-2">
                 <button onClick={()=>runAuth('portal')} className="bg-green-700 text-xs py-2 rounded hover:bg-green-600 transition">Portal 认证</button>
                 <button onClick={()=>runAuth('802.1x')} className="bg-blue-700 text-xs py-2 rounded hover:bg-blue-600 transition">802.1x 认证</button>
                 <button onClick={()=>runAuth('mac')} className="col-span-2 bg-purple-700 text-xs py-2 rounded hover:bg-purple-600 flex justify-center items-center gap-2"><Zap size={14}/>IoT 免密认证 (MAB)</button>
               </div>
             </div>
          </div>

        </div>
      </div>
    </div>
  );
}

// 简单的统计卡片组件
function StatCard({ title, value, color }) {
  const colors = {
    blue: "border-blue-500 text-blue-400",
    green: "border-green-500 text-green-400",
    red: "border-red-500 text-red-400"
  };
  return (
    <div className={`bg-slate-800 p-5 rounded-xl border-l-4 ${colors[color]}`}>
      <div className="text-slate-400 text-sm font-medium uppercase tracking-wider">{title}</div>
      <div className={`text-4xl font-bold mt-1 ${colors[color].split(' ')[1]}`}>{value}</div>
    </div>
  );
}