#!/usr/bin/env python3
"""Merge the 4 upgraded discipline JSONs into ee-unified-spine.json and index.json (local only)."""
import json
import re
from collections import Counter, defaultdict, deque
from pathlib import Path

ROOT = Path('/working_dir/c_067aacad400b7f11/k-system-local')
SUBJ_DIR = ROOT / 'docs' / 'subjects'

# Canonical 4 roles matching math-1981-exp
ROLE_MAP = {
    'axiom': 'axiom',
    'theorem': 'theorem',
    'method': 'method',
    'bridge': 'bridge',
    'circuit_topology': 'method',
    'design': 'method',
    'core': 'theorem',
}

# 1. Load, normalize roles & book_key, and populate top-level source_books on all 4 discipline JSONs
disc_specs = [
    ('ee-circuits-analog', '  ├─ 切片：电路与模拟电子'),
    ('ee-digital-hardware', '  ├─ 切片：数字逻辑与高速硬件'),
    ('ee-signals-dsp', '  ├─ 切片：信号与系统及 DSP'),
    ('ee-control-power', '  └─ 切片：自动控制与电力电子'),
]

disc_data = {}
all_nodes = []
all_edges = []
edge_set = set()
books_by_key = {}
video_by_id = {}

# Map per-discipline vol -> unified 8-volume layout
def map_unified_vol(slug, node):
    v = int(node.get('vol', 1))
    nid = node['id']
    if slug == 'ee-circuits-analog':
        if nid >= 101 or v == 4:
            return 4, '第4篇 器件与模拟IC'
        return v, {1: '第1篇 电路公理', 2: '第2篇 定理与运放', 3: '第3篇 瞬态与频域'}.get(v, f'第{v}篇')
    elif slug == 'ee-digital-hardware':
        return 5, '第5篇 数字与高速硬件'
    elif slug == 'ee-signals-dsp':
        if nid >= 301 or v == 6:
            return 7, '第7篇 现代DSP与估计'
        return 6, '第6篇 信号与经典DSP'
    elif slug == 'ee-control-power':
        return 8, '第8篇 自动控制与电力电子'
    return v, f'第{v}篇'

for slug, _ in disc_specs:
    d_path = SUBJ_DIR / f'{slug}.json'
    d = json.loads(d_path.read_text(encoding='utf-8'))
    disc_books = {}
    for n in d['nodes']:
        # Normalize legacy book_key 'mpc' -> 'rawlings'
        if n.get('book_key') == 'mpc':
            n['book_key'] = 'rawlings'
        # Normalize node role to canonical 4 roles
        raw_role = n.get('role', 'method')
        n['role'] = ROLE_MAP.get(raw_role, 'method')
        for m in n.get('materials', []):
            if m.get('book_key') == 'mpc':
                m['book_key'] = 'rawlings'
            bk = m.get('book_key', '')
            if bk:
                b_obj = {
                    'key': bk,
                    'title': m.get('book_title', bk),
                    'url': m.get('book_url', ''),
                }
                if bk not in disc_books:
                    disc_books[bk] = b_obj
                if bk not in books_by_key:
                    books_by_key[bk] = b_obj

    d['source_books'] = sorted(disc_books.values(), key=lambda x: x['key'])
    if 'subject' in d:
        d['subject']['node_count'] = len(d['nodes'])
        d['subject']['edge_count'] = len(d['edges'])
    d_path.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')
    disc_data[slug] = d

    for n in d['nodes']:
        nc = json.loads(json.dumps(n))
        uvol, ulabel = map_unified_vol(slug, nc)
        nc['vol'] = uvol
        nc['vol_label'] = ulabel
        all_nodes.append(nc)
    for e in d['edges']:
        pair = (e['source'], e['target'])
        if pair not in edge_set:
            edge_set.add(pair)
            all_edges.append({'source': e['source'], 'target': e['target'], 'why': e.get('why', '')})
    for vs in d.get('video_sections', []):
        vid = vs.get('i')
        if vid not in video_by_id:
            video_by_id[vid] = json.loads(json.dumps(vs))
        else:
            merged_kps = sorted(set(video_by_id[vid].get('kp_ids', [])) | set(vs.get('kp_ids', [])))
            video_by_id[vid]['kp_ids'] = merged_kps

node_ids = {n['id'] for n in all_nodes}

# 2. Preserve existing valid cross-discipline edges from previous ee-unified-spine.json + add Wave 5 & Wave 6 bridges
old_unified = json.loads((SUBJ_DIR / 'ee-unified-spine.json').read_text(encoding='utf-8'))
for e in old_unified.get('edges', []):
    pair = (e['source'], e['target'])
    if e['source'] in node_ids and e['target'] in node_ids and pair not in edge_set:
        edge_set.add(pair)
        all_edges.append(e)

new_cross_edges = [
    # Wave 4-5 bridges
    (103, 201, 'MOSFET 物理结构与沟道特性直接决定 CMOS 反相器静态电压传输曲线 (VTC) 与噪声容限'),
    (108, 407, '模拟负反馈环路相位裕度与频率补偿原理直接推广至开关电源 Type II/III 补偿器设计'),
    (27, 206, '信号上升时间对应的有效带宽 f_knee ≈ 0.5/t_r（傅里叶频谱规律）决定 PCB 走线何时必须按传输线分析'),
    (103, 402, '功率 MOSFET/SiC 器件沟道导通电阻与寄生电容直接决定开关损耗、导通损耗与栅极驱动设计'),
    (7, 403, '一阶 RL/RC 充放电瞬态规律在周期开关稳态下化为电感伏秒平衡与电容安秒平衡'),
    (11, 410, 'RLC 串联/并联谐振选频特性为 LLC 谐振变换器软开关 (ZVS/ZCS) 提供物理机制'),
    (26, 401, '离散信号 Z 变换与极零点稳定性分析直接构成离散时间控制系统的脉冲传递函数与 Jury 判据'),
    (99, 301, 'SAR ADC/DAC 采样保持硬件特性与带通采样、零阶保持 (ZOH) 孔径效应形成软硬件闭环'),
    (118, 317, '高速精密 ADC (SAR/Σ-Δ) 的 ENOB、量化噪声底与孔径抖动直接决定实时音频/生物电/AFCI 边缘特征提取的信噪比上限'),
    (115, 313, '射频传输线阻抗匹配与 S 参数宽带回波损耗约束 4G/5G/Wi-Fi OFDM 射频前端的信道平坦度与 EVM'),
    (116, 315, '射频 LNA 与混频器 Friis 噪声系数级联直接决定 FMCW 雷达中频拍频信号的检测灵敏度与最大作用距离'),
    (117, 219, '共模/差模传导干扰与回流路径控制同高速数字板 PDN 目标阻抗、去耦反谐振及同步开关噪声 (SSN) 互为因果'),
    (215, 317, 'MCU/SoC 存储器映射、DMA 零拷贝乒乓缓冲与 NVIC/PLIC 中断嵌套是实现低延迟实时边缘 DSP/AFCI 推理的硬件底座'),
    (216, 414, 'RTOS 抢占调度、优先级反转防护与无锁队列保障数字电源高频控制中断的确定性实时执行'),
    (417, 117, 'SiC/GaN 宽禁带器件高 dv/dt 与 di/dt 软开关过程是开关电源共模 EMI 噪声的核心激发源'),
    (311, 419, '扩展卡尔曼滤波 (EKF) 状态估计理论直接应用于锂电池 2RC Thevenin 等效模型的在线荷电状态 (SOC) 估计'),
    (119, 219, 'PCB 寄生电感/电容布局与混合信号分区接地策略直接决定高速数字 PDN 环路电感与回流完整性'),
    (111, 418, '模拟锁相环 (PLL) 鉴相/环路滤波动力学直接演化为三相并网逆变器的同步旋转坐标系锁相环 (SRF-PLL)'),
    (314, 115, '相控阵波束成形的阵元馈电相位一致性与互耦效应高度依赖射频网络 S 参数与阻抗匹配设计'),
    (217, 216, 'CPU 五级流水线冒险与 MESI Cache 一致性机制直接决定多核 RTOS 上下文切换与无锁队列的内存屏障开销'),
    # Wave 6 cross-discipline bridges (12 new edges)
    (120, 223, 'LDO 低静态电流与高 PSRR 供电特性同嵌入式时钟门控、Sleep/Stop 电源域及动态调频调压 (DVFS) 构成软硬件协同低功耗闭环'),
    (121, 319, '传感器前端惠斯通电桥与光电二极管跨阻放大器 (TIA) 的低噪声前置调理直接决定语音/音频 MFCC 与 ANC/AEC 采集信噪比底限'),
    (122, 422, '高端/低端电流检测与隔离放大器架构为电动汽车双向 OBC 与三电平 NPC 逆变器提供高精度电气隔离相电流采样'),
    (123, 313, '射频功率放大器 (PA) 的非线性失真与数字预失真 (DPD) 直接约束宽带 OFDM 信号的邻道泄漏比 (ACLR) 与误差矢量幅度 (EVM)'),
    (124, 220, 'ESD 瞬态抑制 (TVS) 与浪涌钳位防护是工业与车载 CAN-FD / RS-485 差分现场总线在恶劣电磁环境下可靠通信的物理屏障'),
    (125, 224, '示波器探头补偿、频谱仪与 VNA 校准测量同 JTAG/SWD、DFT 扫描链及 HIL 硬件在环构成从芯片到板级的完整测试验证体系'),
    (220, 422, 'CAN/CAN-FD 确定性仲裁与 EtherCAT 实时现场总线承载电动汽车三电系统与逆变器之间的高速控制指令与安全遥测'),
    (221, 424, '嵌入式安全启动 (Secure Boot)、硬件加密与 TrustZone 隔离为关键控制系统的故障诊断与容错控制 (FTC) 提供可信执行底座'),
    (223, 425, '片上动态调频调压 (DVFS) 与功率器件 Foster/Cauer 瞬态热阻网络共同构成电-热耦合降额保护与寿命预测机制'),
    (320, 421, '粒子滤波 (SMC) 与因子图/SLAM 非线性状态估计为多自由度机器人动力学与计算力矩/阻抗控制提供全局位姿与环境感知'),
    (321, 426, '图信号处理 (GSP) 的图拉普拉斯谱分解与多智能体一致性协议 (Consensus) 共享同一代数图论特征值收敛机理'),
    (119, 425, 'PCB 铜箔铺铜、散热过孔阵列与板级热阻边界条件直接作为功率半导体结温瞬态热阻网络 (Foster/Cauer) 与寿命预测的外部热沉参数'),
    # Wave 7 cross-discipline bridges (12 new edges)
    (126, 324, '开关电容采样保持与 kT/C 热噪声底直接决定压缩感知欠采样模拟前端的信噪比与稀疏重构精度'),
    (128, 325, '射频混频器 IIP3 线性度与小数分频 PLL 相位噪声共同限制大规模 MIMO 阵列收发信机的 EVM 与信道容量'),
    (129, 329, '锁相放大与斩波稳定对 1/f 噪声的抑制为生物电与多通道盲源分离 (ICA/FastICA) 提供高信噪比微弱观测信号'),
    (130, 229, '流水线与时间交织 ADC (TI-ADC) 的高速并行采样数据流直接接入 FPGA HLS 硬件加速流水线进行实时后台校准'),
    (131, 233, '模拟版图共质心匹配、保护环与寄生控制理念延伸至 Chiplet UCIe 硅中介层封装协同与跨芯片寄生建模'),
    (132, 428, '高压数字电容/磁隔离器 (高 CMTI) 与电平移位驱动是多电平级联 H 桥 (CHB) 与 MMC 子模块可靠开关的物理屏障'),
    (132, 433, '高压隔离接口与高速隔离驱动器支撑固态变压器 (SST) 双有源桥 (DAB) 高频隔离级的安全移相控制'),
    (228, 330, '脉动阵列 (Systolic Array) 与 NPU 数据流 (WS/OS/RS) 为边缘 TinyML DSP 卷积与定点推理提供硬件算力底座'),
    (229, 427, 'FPGA HLS 硬件流水线与 DSP48 并行加速将显式 MPC / OSQP 二次规划求解压缩至微秒级实时控制周期'),
    (231, 424, 'ISO 26262 ASIL-D 双核锁步与 ECC SECDED 硬件容错同控制系统故障诊断与容错控制 (FTC) 构成软硬件全栈功能安全'),
    (327, 430, '阵列超分辨子空间分解与克拉美-罗下界 (CRLB) 精度分析直接指导电机高频注入 (HFI) 零速转子位置观测的抗噪极限'),
    (330, 432, '边缘轻量级定点 DSP 流水线与高速传感器滤波为四旋翼无人机 SE(3) 几何姿态控制提供低延迟机载状态反馈'),
    # Wave 8 cross-discipline bridges (12 new edges)
    (133, 331, '毫米波微带耦合器与威尔金森功分器的宽带隔离与回波损耗直接支撑线性调频 (LFM) 雷达收发隔离与脉冲压缩前端'),
    (134, 332, '高速电流舵 DAC 的动态元件匹配 (DEM) 与高 SFDR 是软件无线电 (SDR) 数字上变频 (DUC) 宽带发射链路的核心指标'),
    (135, 332, '开关电容与连续时间 Gm-C 模拟抗混叠滤波器和软件无线电 CIC/半带数字抽取滤波链共同构成混合信号滤波架构'),
    (136, 438, '能量采集微瓦级 MPPT 与冷启动电荷泵理念同燃料电池高升压交错 Boost 与多源能量管理 (EMS) 共享最大功率追踪机理'),
    (137, 435, '音频 Class-D 功放的 PWM 死区失真与 LC 解调滤波分析直接对应电力电子逆变器 SVPWM/SHE-PWM 调制与谐波抑制'),
    (138, 239, '硅光子高速 TIA 与光通信模拟前端同 3D-IC 混合键合及共封装光学 (CPO) 共同突破片间高速互连带宽瓶颈'),
    (234, 334, '现代 GPU SIMT 并行微架构与 Tensor Core 为医学成像 CT 滤波反投影 (FBP) 与 MRI k-空间重建提供实时算力加速'),
    (235, 331, '片上 AXI4 高吞吐突发传输与 DMA 仲裁支撑脉冲多普勒雷达实时 LFM 脉冲压缩与二维 CFAR 矩阵流式计算'),
    (236, 437, '开源 RISC-V 处理器与矢量扩展 (RVV) 为自动驾驶车辆横向 MPC 与路径规划提供可定制低功耗实时算力平台'),
    (335, 437, 'GNSS 卫星导航载波相位 RTK 厘米级定位为自动驾驶车辆 Pure Pursuit、Stanley 与横向 MPC 提供全局参考轨迹基准'),
    (335, 440, 'GNSS 精密定轨与多普勒测速同航天器四元数姿态动力学 (ADCS) 结合完成在轨导航与姿态协同控制'),
    (336, 439, '统计检测 GLRT 与贝叶斯 MMSE 估计理论为非线性系统高增益观测器、扩张状态观测器 (ESO) 与 N4SID 辨识提供抗噪边界'),
    # Wave 9 cross-discipline bridges (12 new edges)
    (140, 245, '晶体振荡器 TCXO/OCXO 的低老化温漂时钟基准支撑时间敏感网络 (TSN) 硬件时间戳与确定性实时 SoC 同步'),
    (141, 341, '生物医学模拟前端 (Bio-AFE) 的右腿驱动与高共模抑制放大为脑机接口 (BCI) 共空间模式解码提供微伏级 EEG 采集'),
    (142, 339, '宽带天线 Bode-Fano 阻抗带宽极限与极化特性直接影响 Rayleigh/Rician 多径衰落信道下的分集增益'),
    (144, 244, '高速 StrongARM 锁存比较器与游标 TDC 时间分辨技术直接应用于 LPDDR5X/GDDR6 写入均衡与相位校准'),
    (145, 445, '精密电容/电感微弱位移读出电路为软体机器人与串行弹性驱动器 (SEA) 提供高分辨弹性形变力矩传感反馈'),
    (146, 246, '模拟存内计算 (Analog CiM) 交叉阵列与可重构 CGRA 数据流架构共同探索突破冯·诺依曼存储墙的能效边界'),
    (241, 338, '基带硬件加速 CORDIC 流水线与定点位宽优化为星载与机载 SAR 距离-多普勒实时成像提供低功耗算力'),
    (242, 447, '112G PAM4 数据中心交换芯片与 AI 集群算力节点直接驱动 48V-1V 垂直供电 (VPD) 与多相瞬态供电革新'),
    (243, 447, '片上系统 UPF 多电压域与电源门控快速唤醒瞬态负载对板级 48V-1V 多相 Buck 提出微秒级动态响应要求'),
    (245, 444, '时间敏感网络 (TSN) 硬件调度与确定性中断同事件触发控制 (ETC) 共同优化工业网络化控制带宽与时延'),
    (344, 424, '工业设备振动包络解调与轴承故障特征频率提取为系统级故障诊断与容错控制 (FTC) 提供早期异常残差输入'),
    (117, 441, '共模与差模传导干扰物理耦合机制直接指导电力电子 LISN 测量等效电路与有源/无源 EMI 滤波器设计'),
]
for src, dst, why in new_cross_edges:
    if src in node_ids and dst in node_ids and (src, dst) not in edge_set:
        edge_set.add((src, dst))
        all_edges.append({'source': src, 'target': dst, 'why': why})

# 3. Validate DAG acyclicity on unified graph
indeg = {i: 0 for i in node_ids}
adj = defaultdict(list)
for e in all_edges:
    adj[e['source']].append(e['target'])
    indeg[e['target']] += 1
q = deque([i for i, deg in indeg.items() if deg == 0])
visited = 0
while q:
    u = q.popleft()
    visited += 1
    for v in adj[u]:
        indeg[v] -= 1
        if indeg[v] == 0:
            q.append(v)
assert visited == len(node_ids), f'Cycle detected! visited={visited}, total={len(node_ids)}'

# 4. Build unified ee-unified-spine.json
total_mats = sum(len(n.get('materials', [])) for n in all_nodes)
total_ex = sum(len(m.get('examples', [])) for n in all_nodes for m in n.get('materials', []))
total_exer = sum(len(m.get('exercises', [])) for n in all_nodes for m in n.get('materials', []))
unique_books = sorted(books_by_key.values(), key=lambda x: x['key'])
role_counts = Counter(n.get('role') for n in all_nodes)
assert set(role_counts.keys()) <= {'axiom', 'theorem', 'method', 'bridge'}, f'Invalid roles: {role_counts}'

vol_meta = [
    {'id': 1, 'label': '第1篇 电路公理', 'sub': '元件与拓扑约束', 'color': '#EFF6FF', 'accent': '#1D4ED8'},
    {'id': 2, 'label': '第2篇 定理与运放', 'sub': '网络等效与运放前端', 'color': '#F0FDF4', 'accent': '#15803D'},
    {'id': 3, 'label': '第3篇 瞬态与频域', 'sub': '相量、谐振与 s 域', 'color': '#FEFCE8', 'accent': '#B45309'},
    {'id': 4, 'label': '第4篇 器件与模拟IC', 'sub': 'PN结、BJT/MOS、反馈与噪声', 'color': '#FFF7ED', 'accent': '#C2410C'},
    {'id': 5, 'label': '第5篇 数字与高速硬件', 'sub': 'RTL/STA/CDC、CMOS VLSI、SI/PI', 'color': '#FAF5FF', 'accent': '#7E22CE'},
    {'id': 6, 'label': '第6篇 信号与经典DSP', 'sub': 'LTI、Laplace/Z/FFT、滤波器', 'color': '#ECFEFF', 'accent': '#0E7490'},
    {'id': 7, 'label': '第7篇 现代DSP与估计', 'sub': '多速率、谱估计、自适应、Kalman', 'color': '#FFF1F2', 'accent': '#BE123C'},
    {'id': 8, 'label': '第8篇 自动控制与电力电子', 'sub': 'PID/状态空间/MPC、DC-DC/小信号/PFC', 'color': '#F0FDFA', 'accent': '#0F766E'},
]

unified = {
    'subject': {
        'slug': 'ee-unified-spine',
        'name': f'电子·信号·控制 ({len(all_nodes)} 节点统一主线·{len(unique_books)}本原书)',
        'short_name': '电子·信号·控制',
        'description': (
            f'{len(unique_books)} 部网盘原版教材合流于四大学科统一演绎主线：'
            f'{len(all_nodes)} 个核心知识点、{len(all_edges)} 条严格无环演绎边、'
            f'{total_mats} 份多书对照教材卡、{total_ex} 道分书例题与 {total_exer} 道分书习题。'
        ),
        'livebook_url': './livebooks/ee-lab-workbench.html',
        'books': [{'title': b['title'], 'url': b['url']} for b in unique_books],
        'vol_meta': vol_meta,
        'track_meta': old_unified['subject']['track_meta'],
        'presets': {
            'all': {'label': f'全景模式（全部 {len(all_nodes)} 节点 · {len(unique_books)} 本原书）', 'ids': []},
            'chain_circuits': {'label': f"主线①：电路与模拟电子（{len(disc_data['ee-circuits-analog']['nodes'])} 节点 · {len(disc_data['ee-circuits-analog']['source_books'])} 本原书）", 'ids': [n['id'] for n in disc_data['ee-circuits-analog']['nodes']]},
            'chain_digital': {'label': f"主线②：数字逻辑与高速硬件（{len(disc_data['ee-digital-hardware']['nodes'])} 节点 · {len(disc_data['ee-digital-hardware']['source_books'])} 本原书）", 'ids': [n['id'] for n in disc_data['ee-digital-hardware']['nodes']]},
            'chain_dsp': {'label': f"主线③：信号与系统及 DSP（{len(disc_data['ee-signals-dsp']['nodes'])} 节点 · {len(disc_data['ee-signals-dsp']['source_books'])} 本原书）", 'ids': [n['id'] for n in disc_data['ee-signals-dsp']['nodes']]},
            'chain_control_power': {'label': f"主线④：自动控制与电力电子（{len(disc_data['ee-control-power']['nodes'])} 节点 · {len(disc_data['ee-control-power']['source_books'])} 本原书）", 'ids': [n['id'] for n in disc_data['ee-control-power']['nodes']]},
        },
        'node_count': len(all_nodes),
        'edge_count': len(all_edges),
    },
    'source_books': unique_books,
    'nodes': all_nodes,
    'edges': all_edges,
    'video_sections': [video_by_id[k] for k in sorted(video_by_id)],
}

u_path = SUBJ_DIR / 'ee-unified-spine.json'
u_text = json.dumps(unified, ensure_ascii=False, indent=2)
assert '$' not in u_text, 'Found $ in ee-unified-spine.json!'
assert not re.search(r'\\(?:frac|int|sum|sqrt|alpha|beta|omega|theta|cdot|times)\b', u_text), 'Found raw LaTeX!'
u_path.write_text(u_text, encoding='utf-8')

# 5. Update docs/subjects/index.json
idx_path = SUBJ_DIR / 'index.json'
idx = json.loads(idx_path.read_text(encoding='utf-8'))
new_idx = []
for entry in idx:
    s = entry['slug']
    if s == 'ee-unified-spine':
        entry['name'] = unified['subject']['name']
        entry['node_count'] = len(all_nodes)
        entry['edge_count'] = len(all_edges)
        entry['description'] = unified['subject']['description']
    elif s in disc_data:
        dd = disc_data[s]
        bks = dd['source_books']
        label_map = dict(disc_specs)
        entry['name'] = f"{label_map[s]} ({len(dd['nodes'])}节点·{len(bks)}本书)"
        entry['node_count'] = len(dd['nodes'])
        entry['edge_count'] = len(dd['edges'])
    new_idx.append(entry)
idx_path.write_text(json.dumps(new_idx, ensure_ascii=False, indent=2), encoding='utf-8')

intra_edges = sum(len(disc_data[s]['edges']) for s, _ in disc_specs)
cross_edges = len(all_edges) - intra_edges
print(f"MERGED OK: nodes={len(all_nodes)}, edges={len(all_edges)} (intra={intra_edges}, cross={cross_edges}), mats={total_mats}, ex={total_ex}, exer={total_exer}, books={len(unique_books)}, vids={len(unified['video_sections'])}, roles={dict(role_counts)}")
