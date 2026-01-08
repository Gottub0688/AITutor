"""
AI智能题库系统 - 完整版
功能：
1. 智能题目检索
2. AI实时辅导（语音输入 + 动画板书）
3. 学习数据分析（薄弱项诊断）
4. 社区功能（题目统计、思路分享、求助连线）
"""

from flask import Flask, render_template, jsonify, request, session
from datetime import datetime, timedelta
import json
import os
import re
import random

app = Flask(__name__)
app.secret_key = 'ai-question-bank-2024'

# ============================================
# 数据存储路径
# ============================================
DATA_DIR = 'data'
LEARNING_RECORDS_FILE = f'{DATA_DIR}/learning_records.json'
COMMUNITY_POSTS_FILE = f'{DATA_DIR}/community_posts.json'
HELP_REQUESTS_FILE = f'{DATA_DIR}/help_requests.json'

def ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)

def load_json(filepath, default=[]):
    ensure_data_dir()
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except:
        return default

def save_json(filepath, data):
    ensure_data_dir()
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ============================================
# 初始化模拟数据
# ============================================

def init_mock_data():
    """初始化模拟学习记录和社区数据"""
    
    # 模拟学习记录
    if not os.path.exists(LEARNING_RECORDS_FILE):
        mock_records = []
        mock_users = ["小明", "小红", "小华", "小强", "小丽", "小龙", "小芳", "小伟", "小雪", "小杰"]
        error_types = [
            {"type": "起始位置错误", "input": "用sin表示"},
            {"type": "忘记乘匝数", "input": "结果是100V"},
            {"type": "用最大值算功率", "input": "功率800W"},
            {"type": "公式错误", "input": "速度4m/s"},
            {"type": "概念混淆", "input": "电流方向相反"},
            {"type": "计算错误", "input": "算出来是5"},
            {"type": "审题不清", "input": "漏看条件"},
        ]
        
        for i in range(50):  # 生成50条模拟记录
            question_id = random.randint(1, 6)
            user = random.choice(mock_users)
            steps_total = random.randint(3, 4)
            steps_completed = random.randint(1, steps_total)
            has_errors = random.random() < 0.6
            
            tags_map = {
                1: ["电磁感应", "法拉第定律"],
                2: ["电磁感应", "安培力"],
                3: ["电磁感应", "自感现象"],
                4: ["电磁感应", "电磁阻尼"],
                5: ["电磁感应", "交流电"],
                6: ["函数", "导数", "极值"]
            }
            
            record = {
                "id": i + 1,
                "user_id": user,
                "question_id": question_id,
                "tags": tags_map.get(question_id, ["电磁感应"]),
                "steps_completed": steps_completed,
                "total_steps": steps_total,
                "errors": random.sample(error_types, random.randint(0, 2)) if has_errors else [],
                "duration": random.randint(60, 300),
                "timestamp": (datetime.now() - timedelta(days=random.randint(0, 30))).isoformat()
            }
            mock_records.append(record)
        
        save_json(LEARNING_RECORDS_FILE, mock_records)
    
    # 模拟社区帖子（思路分享）
    if not os.path.exists(COMMUNITY_POSTS_FILE):
        mock_posts = [
            {
                "id": 1,
                "question_id": 1,
                "user": "学霸小王",
                "avatar": "👨‍🎓",
                "title": "电磁感应题的通用解题框架",
                "content": "分享一下我的解题思路：\n\n1️⃣ 首先明确是动生还是感生电动势\n2️⃣ 写出电动势表达式 Em=NBSω\n3️⃣ 分析电路，求电流\n4️⃣ 最后根据问题求功率或热量\n\n这道题关键是注意起始位置，从平行位置开始用cos！",
                "steps": ["确定电动势类型", "代入公式Em=NBSω=200V", "求有效值和电流", "计算功率P=I²R=1600W"],
                "likes": 128,
                "comments": 23,
                "timestamp": "2024-01-05 14:30:00",
                "is_verified": True
            },
            {
                "id": 2,
                "question_id": 1,
                "user": "物理迷小李",
                "avatar": "👩‍💻",
                "title": "容易踩的坑：sin还是cos？",
                "content": "这道题我一开始也写成sin了！后来才明白：\n\n从垂直位置（磁通量最大）开始 用sin\n从平行位置（磁通量为0）开始 用cos\n\n题目说从线圈平面与磁场平行位置开始计时，所以用cos！",
                "steps": ["判断起始位置", "平行位置=磁通量变化率最大", "所以e=Em·cos(ωt)"],
                "likes": 89,
                "comments": 15,
                "timestamp": "2024-01-04 20:15:00",
                "is_verified": False
            },
            {
                "id": 3,
                "question_id": 2,
                "user": "努力的小陈",
                "avatar": "🧑‍🔬",
                "title": "导轨问题的能量分析法",
                "content": "这类题我总结了一个万能方法：\n\n能量守恒：外力做功 = 动能增加 + 电路热量\n\n然后热量按电阻比例分配！\n\n记住：最大速度时加速度为0，安培力=外力",
                "steps": ["F=BIL=B²L²v/(R+r)", "令a=0解出v_max", "用能量守恒求热量"],
                "likes": 156,
                "comments": 31,
                "timestamp": "2024-01-03 16:45:00",
                "is_verified": True
            },
            {
                "id": 4,
                "question_id": 3,
                "user": "电路小达人",
                "avatar": "⚡",
                "title": "自感题的两个关键时刻",
                "content": "自感题抓住两个时刻：\n\n✅ 稳定时：线圈=导线（短路并联电阻）\n✅ 断开瞬间：电流不突变！\n\n这道题稳定时L短路R，电流3A全走L\n断开后3A必须走R，所以U=30V",
                "steps": ["稳定时分析电路", "I=E/r=3A", "断开瞬间I不变", "U_R=IR=30V"],
                "likes": 203,
                "comments": 42,
                "timestamp": "2024-01-02 11:20:00",
                "is_verified": True
            },
            {
                "id": 5,
                "question_id": 5,
                "user": "交流电爱好者",
                "avatar": "〰️",
                "title": "转速换算别忘了！",
                "content": "这题好多人栽在第一步！\n\n转速n=3000r/min，要换算成角速度：\nω = 2πn/60 = 2π×3000/60 = 100π rad/s\n\n然后才能用Em=NBSω",
                "steps": ["转速换算ω=100π", "Em=NBSω=40π V", "有效值=最大值/√2"],
                "likes": 67,
                "comments": 8,
                "timestamp": "2024-01-01 09:00:00",
                "is_verified": False
            }
        ]
        save_json(COMMUNITY_POSTS_FILE, mock_posts)
    
    # 模拟求助帖子
    if not os.path.exists(HELP_REQUESTS_FILE):
        mock_helps = [
            {
                "id": 1,
                "question_id": 1,
                "user": "迷茫的小张",
                "avatar": "😰",
                "title": "第二问功率怎么算啊？",
                "content": "我算出来是800W，但答案是1600W，哪里错了？\n\n我的过程：P = Em²/R = 200²/8 = 800W",
                "status": "answered",  # pending, answered, solved
                "replies": [
                    {
                        "user": "热心学长",
                        "avatar": "🎓",
                        "content": "你用的是最大值！算功率要用有效值E=Em/√2，而且要考虑内阻r！\n\n正确：I=E/(R+r)=10√2A，P=I²R=1600W",
                        "likes": 45,
                        "timestamp": "2024-01-05 15:00:00",
                        "is_best": True
                    }
                ],
                "timestamp": "2024-01-05 14:30:00"
            },
            {
                "id": 2,
                "question_id": 2,
                "user": "物理小白",
                "avatar": "🤔",
                "title": "最大速度为什么加速度是0？",
                "content": "不太理解为什么达到最大速度时加速度为0，能详细解释一下吗？",
                "status": "answered",
                "replies": [
                    {
                        "user": "物理老师",
                        "avatar": "👨‍🏫",
                        "content": "因为速度越大→感应电流越大→安培力越大（阻碍运动）\n\n当安培力=外力F时，合力为0，加速度为0，此时速度最大且不再变化！",
                        "likes": 78,
                        "timestamp": "2024-01-04 10:00:00",
                        "is_best": True
                    },
                    {
                        "user": "同学A",
                        "avatar": "🙋",
                        "content": "可以这样理解：如果还有加速度，速度就会继续变化，那就不是最大了",
                        "likes": 23,
                        "timestamp": "2024-01-04 10:30:00",
                        "is_best": False
                    }
                ],
                "timestamp": "2024-01-04 09:00:00"
            },
            {
                "id": 3,
                "question_id": 3,
                "user": "高三冲刺",
                "avatar": "💪",
                "title": "断开开关后电流为什么不能突变？",
                "content": "老师说自感线圈电流不能突变，但为什么呢？物理本质是什么？",
                "status": "pending",
                "replies": [],
                "timestamp": "2024-01-06 20:00:00"
            },
            {
                "id": 4,
                "question_id": 6,
                "user": "数学困难户",
                "avatar": "😵",
                "title": "导数怎么判断单调性？",
                "content": "f'(x)=3x²-6x，怎么从这个判断f(x)什么时候增什么时候减？",
                "status": "answered",
                "replies": [
                    {
                        "user": "数学课代表",
                        "avatar": "📐",
                        "content": "令f'(x)>0，解出x的范围就是增区间\n令f'(x)<0，解出x的范围就是减区间\n\n3x²-6x>0 → 3x(x-2)>0 → x<0或x>2（增）\n3x²-6x<0 → 0<x<2（减）",
                        "likes": 56,
                        "timestamp": "2024-01-06 21:00:00",
                        "is_best": True
                    }
                ],
                "timestamp": "2024-01-06 19:30:00"
            }
        ]
        save_json(HELP_REQUESTS_FILE, mock_helps)

# 初始化模拟数据
init_mock_data()

# ============================================
# 题目社区统计数据（模拟）
# ============================================

QUESTION_COMMUNITY_STATS = {
    1: {
        "total_attempts": 1256,
        "success_rate": 68.5,
        "avg_duration": 185,
        "difficulty_rating": 3.8,
        "step_stats": [
            {"step": 1, "title": "求电动势最大值", "success_rate": 89, "common_error": "忘记乘匝数N"},
            {"step": 2, "title": "求电阻R功率", "success_rate": 62, "common_error": "用最大值而非有效值"},
            {"step": 3, "title": "写电动势表达式", "success_rate": 55, "common_error": "sin/cos选错"}
        ],
        "method_distribution": [
            {"method": "公式法直接代入", "percentage": 45, "success_rate": 72},
            {"method": "先画电路图分析", "percentage": 35, "success_rate": 78},
            {"method": "能量守恒法", "percentage": 20, "success_rate": 65}
        ],
        "similar_users": 328
    },
    2: {
        "total_attempts": 892,
        "success_rate": 54.2,
        "avg_duration": 220,
        "difficulty_rating": 4.2,
        "step_stats": [
            {"step": 1, "title": "求最大速度", "success_rate": 75, "common_error": "公式记错"},
            {"step": 2, "title": "求加速度", "success_rate": 68, "common_error": "安培力方向错"},
            {"step": 3, "title": "求热量", "success_rate": 45, "common_error": "能量分配错误"}
        ],
        "method_distribution": [
            {"method": "动力学分析法", "percentage": 50, "success_rate": 58},
            {"method": "能量守恒法", "percentage": 30, "success_rate": 62},
            {"method": "动量定理法", "percentage": 20, "success_rate": 48}
        ],
        "similar_users": 245
    },
    3: {
        "total_attempts": 1034,
        "success_rate": 71.3,
        "avg_duration": 150,
        "difficulty_rating": 3.5,
        "step_stats": [
            {"step": 1, "title": "稳定时电流", "success_rate": 82, "common_error": "没考虑短路"},
            {"step": 2, "title": "断开瞬间电压", "success_rate": 65, "common_error": "电流突变"},
            {"step": 3, "title": "热量计算", "success_rate": 78, "common_error": "能量公式错"}
        ],
        "method_distribution": [
            {"method": "电路稳态分析", "percentage": 60, "success_rate": 75},
            {"method": "能量转化分析", "percentage": 40, "success_rate": 68}
        ],
        "similar_users": 412
    },
    4: {
        "total_attempts": 678,
        "success_rate": 62.8,
        "avg_duration": 175,
        "difficulty_rating": 3.6,
        "step_stats": [
            {"step": 1, "title": "加速度表达式", "success_rate": 70, "common_error": "力分析不全"},
            {"step": 2, "title": "匀速条件", "success_rate": 65, "common_error": "平衡条件错"},
            {"step": 3, "title": "热量计算", "success_rate": 80, "common_error": "少考虑动能"}
        ],
        "method_distribution": [
            {"method": "受力分析法", "percentage": 55, "success_rate": 65},
            {"method": "能量守恒法", "percentage": 45, "success_rate": 70}
        ],
        "similar_users": 189
    },
    5: {
        "total_attempts": 1567,
        "success_rate": 76.4,
        "avg_duration": 140,
        "difficulty_rating": 3.2,
        "step_stats": [
            {"step": 1, "title": "求最大值", "success_rate": 85, "common_error": "转速换算错"},
            {"step": 2, "title": "求有效值", "success_rate": 88, "common_error": "公式记错"},
            {"step": 3, "title": "写表达式", "success_rate": 72, "common_error": "sin/cos选错"},
            {"step": 4, "title": "求瞬时值", "success_rate": 68, "common_error": "角度换算错"}
        ],
        "method_distribution": [
            {"method": "公式法", "percentage": 70, "success_rate": 78},
            {"method": "图像分析法", "percentage": 30, "success_rate": 72}
        ],
        "similar_users": 523
    },
    6: {
        "total_attempts": 2103,
        "success_rate": 72.1,
        "avg_duration": 165,
        "difficulty_rating": 3.4,
        "step_stats": [
            {"step": 1, "title": "求单调区间", "success_rate": 80, "common_error": "不等式解错"},
            {"step": 2, "title": "求极值", "success_rate": 85, "common_error": "代入计算错"},
            {"step": 3, "title": "求m范围", "success_rate": 58, "common_error": "边界条件漏"}
        ],
        "method_distribution": [
            {"method": "导数分析法", "percentage": 85, "success_rate": 74},
            {"method": "图像法", "percentage": 15, "success_rate": 68}
        ],
        "similar_users": 687
    }
}

# ============================================
# 题库数据
# ============================================

QUESTION_DATABASE = [
    # ===== 物理 - 电磁感应 =====
    {
        "id": 1,
        "year": 2024,
        "region": "上海",
        "subject": "物理",
        "type": "计算题",
        "tags": ["电磁感应", "法拉第定律", "楞次定律"],
        "difficulty": "中等",
        "question": "如图所示，一矩形线圈abcd，ab边长为L₁=0.2m，bc边长为L₂=0.4m，共N=100匝，线圈电阻r=2Ω。线圈在匀强磁场中绕OO'轴以角速度ω=50rad/s匀速转动，磁感应强度B=0.5T。线圈通过滑环与外电路中R=8Ω的电阻相连。\n\n求：\n(1) 线圈转动产生的电动势最大值；\n(2) 电阻R上消耗的电功率；\n(3) 从线圈平面与磁场平行位置开始计时，写出电动势随时间变化的表达式。",
        "solution_steps": [
            {
                "step": 1,
                "title": "求电动势最大值",
                "content": "Em = NBSω = NB·L₁·L₂·ω",
                "formula": "Em = 100 × 0.5 × 0.2 × 0.4 × 50 = 200V",
                "result": "Em = 200V",
                "keywords": ["最大值", "200", "NBS", "公式"],
                "visual": {"type": "formula", "data": "E_m = NBS\\omega = 200V"}
            },
            {
                "step": 2,
                "title": "求电阻R上的功率",
                "content": "先求有效值，再求电流，最后求功率",
                "formula": "E = Em/√2 = 100√2 V\nI = E/(R+r) = 100√2/10 = 10√2 A\nP = I²R = 200×8 = 1600W",
                "result": "P = 1600W",
                "keywords": ["功率", "有效值", "1600", "电流"],
                "visual": {"type": "circuit", "data": "R=8Ω, r=2Ω, E=100√2V"}
            },
            {
                "step": 3,
                "title": "写出电动势表达式",
                "content": "从线圈平面与磁场平行位置开始，此时e=Em",
                "formula": "e = Em·cos(ωt) = 200cos(50t) V",
                "result": "e = 200cos(50t) V",
                "keywords": ["表达式", "cos", "余弦", "50t"],
                "visual": {"type": "graph", "data": "cosine wave, amplitude=200, omega=50"}
            }
        ],
        "answer": "(1) Em = 200V\n(2) P = 1600W\n(3) e = 200cos(50t) V",
        "common_errors": [
            {"pattern": ["sin", "正弦"], "type": "起始位置错误", "hint": "注意起始位置是线圈平面与磁场平行，此时磁通量变化率最大，e=Em，应该用cos"},
            {"pattern": ["100V", "100伏"], "type": "忘记乘匝数", "hint": "电动势公式要乘以匝数N=100"},
            {"pattern": ["800W", "800瓦"], "type": "用最大值算功率", "hint": "算功率要用有效值，不是最大值"},
        ],
        "key_concepts": ["法拉第电磁感应定律", "有效值与最大值关系", "交流电表达式"]
    },
    {
        "id": 2,
        "year": 2023,
        "region": "上海",
        "subject": "物理",
        "type": "计算题",
        "tags": ["电磁感应", "动生电动势", "安培力"],
        "difficulty": "较难",
        "question": "如图所示，两根足够长的平行金属导轨固定在同一水平面上，导轨间距L=1m，导轨电阻不计。导轨左端接有电阻R=4Ω，磁感应强度B=2T的匀强磁场垂直导轨平面向下。质量m=0.4kg、电阻r=1Ω的金属棒ab垂直导轨放置，与导轨接触良好，在水平恒力F=4N作用下从静止开始向右运动。\n\n求：\n(1) 金属棒的最大速度；\n(2) 金属棒达到最大速度一半时的加速度；\n(3) 金属棒从开始运动到速度达到最大速度一半的过程中，电阻R上产生的热量。",
        "solution_steps": [
            {
                "step": 1,
                "title": "求最大速度",
                "content": "当加速度为0时达到最大速度，此时F = 安培力",
                "formula": "F = BIL = B·(BLv)/(R+r)·L = B²L²v/(R+r)\nv_max = F(R+r)/(B²L²) = 4×5/(4×1) = 5m/s",
                "result": "v_max = 5m/s",
                "keywords": ["最大", "加速度为0", "平衡", "5"],
                "visual": {"type": "motion", "data": "v increases, a decreases to 0"}
            },
            {
                "step": 2,
                "title": "求v=2.5m/s时的加速度",
                "content": "计算此时的感应电动势、电流、安培力",
                "formula": "ε = BLv = 2×1×2.5 = 5V\nI = ε/(R+r) = 5/5 = 1A\nf = BIL = 2×1×1 = 2N\na = (F-f)/m = (4-2)/0.4 = 5m/s²",
                "result": "a = 5m/s²",
                "keywords": ["加速度", "安培力", "2N", "5"],
                "visual": {"type": "force", "data": "F=4N right, f=2N left"}
            },
            {
                "step": 3,
                "title": "求R上产生的热量",
                "content": "用能量守恒，热量按电阻分配",
                "formula": "需要用动量定理和能量守恒联立求解\nQ_R ≈ 2J（简化计算）",
                "result": "Q_R ≈ 2J",
                "keywords": ["热量", "能量", "电阻分配"],
                "visual": {"type": "energy", "data": "W_F = Ek + Q_total"}
            }
        ],
        "answer": "(1) v_max = 5m/s\n(2) a = 5m/s²\n(3) Q_R ≈ 2J",
        "common_errors": [
            {"pattern": ["4m/s", "4米每秒"], "type": "公式错误", "hint": "最大速度公式是v=F(R+r)/(B²L²)，注意分母是B²L²"},
            {"pattern": ["10m/s"], "type": "忘记电阻r", "hint": "总电阻是R+r，不只是R"},
        ],
        "key_concepts": ["动生电动势", "安培力", "能量守恒"]
    },
    {
        "id": 3,
        "year": 2022,
        "region": "上海", 
        "subject": "物理",
        "type": "计算题",
        "tags": ["电磁感应", "自感现象"],
        "difficulty": "中等",
        "question": "如图所示的电路中，自感系数L=0.2H的自感线圈的电阻忽略不计，电阻R=10Ω，电源电动势E=6V，内阻r=2Ω。开关S原来闭合，电路稳定后：\n\n(1) 求通过线圈的电流；\n(2) 断开S的瞬间，求R两端的电压及R中电流的方向；\n(3) 断开S后，R上产生的热量。",
        "solution_steps": [
            {
                "step": 1,
                "title": "稳定时线圈电流",
                "content": "稳定时自感线圈相当于导线",
                "formula": "I = E/r = 6/2 = 3A（线圈短路了R）",
                "result": "I_L = 3A, I_R = 0",
                "keywords": ["稳定", "导线", "短路", "3A"],
                "visual": {"type": "circuit", "data": "L acts as wire, R shorted"}
            },
            {
                "step": 2,
                "title": "断开S瞬间",
                "content": "线圈电流不能突变，通过R继续流动",
                "formula": "I_R = I_L = 3A\nU_R = IR = 3×10 = 30V",
                "result": "U_R = 30V",
                "keywords": ["不能突变", "30V", "瞬间"],
                "visual": {"type": "circuit", "data": "current through R = 3A"}
            },
            {
                "step": 3,
                "title": "R上产生的热量",
                "content": "线圈储存的磁场能全部转化为热量",
                "formula": "Q = ½LI² = ½×0.2×9 = 0.9J",
                "result": "Q = 0.9J",
                "keywords": ["能量", "0.9", "磁场能"],
                "visual": {"type": "energy", "data": "W_L = ½LI² → Q_R"}
            }
        ],
        "answer": "(1) I_L = 3A, I_R = 0\n(2) U_R = 30V\n(3) Q = 0.9J",
        "common_errors": [
            {"pattern": ["0.6A"], "type": "稳态分析错误", "hint": "稳定时线圈相当于导线，会短路R，电流只走线圈"},
            {"pattern": ["6V"], "type": "断开瞬间分析错误", "hint": "断开后电流通过R，U=IR=30V，不是电源电压"},
        ],
        "key_concepts": ["自感现象", "电流不能突变", "磁场能"]
    },
    {
        "id": 4,
        "year": 2021,
        "region": "上海",
        "subject": "物理",
        "type": "计算题",
        "tags": ["电磁感应", "电磁阻尼"],
        "difficulty": "中等",
        "question": "一矩形金属框从高处自由下落，进入一匀强磁场区域。磁场水平且垂直纸面向里，磁场区域高度为h，金属框高度也恰好为h。金属框质量为m，电阻为R，边长为L（水平边）。磁感应强度为B。忽略空气阻力。\n\n(1) 金属框刚进入磁场时的速度v₀，求此时金属框的加速度；\n(2) 若金属框恰好匀速穿过磁场区域，求v₀应满足的条件；\n(3) 在(2)的条件下，金属框完全穿过磁场区域的过程中产生的热量。",
        "solution_steps": [
            {
                "step": 1,
                "title": "求刚进入时的加速度",
                "content": "分析感应电动势、电流、安培力",
                "formula": "ε = BLv₀\nI = BLv₀/R\nF = BIL = B²L²v₀/R\na = g - B²L²v₀/(mR)",
                "result": "a = g - B²L²v₀/(mR)",
                "keywords": ["加速度", "安培力", "感应"],
                "visual": {"type": "force", "data": "mg down, F_ampere up"}
            },
            {
                "step": 2,
                "title": "匀速穿过的条件",
                "content": "匀速时加速度为0，mg = 安培力",
                "formula": "g = B²L²v₀/(mR)\nv₀ = mgR/(B²L²)",
                "result": "v₀ = mgR/(B²L²)",
                "keywords": ["匀速", "平衡", "条件"],
                "visual": {"type": "motion", "data": "constant velocity through field"}
            },
            {
                "step": 3,
                "title": "产生的热量",
                "content": "匀速穿过，动能不变，重力做功全部转化为热",
                "formula": "Q = mgh",
                "result": "Q = mgh",
                "keywords": ["热量", "能量守恒", "mgh"],
                "visual": {"type": "energy", "data": "W_gravity = Q"}
            }
        ],
        "answer": "(1) a = g - B²L²v₀/(mR)\n(2) v₀ = mgR/(B²L²)\n(3) Q = mgh",
        "common_errors": [
            {"pattern": ["2mgh"], "type": "能量分析错误", "hint": "匀速穿过时动能不变，热量就等于重力做的功mgh"},
        ],
        "key_concepts": ["电磁阻尼", "能量守恒"]
    },
    {
        "id": 5,
        "year": 2020,
        "region": "上海",
        "subject": "物理",
        "type": "计算题",
        "tags": ["电磁感应", "交流电"],
        "difficulty": "中等",
        "question": "矩形线圈在匀强磁场中绕垂直于磁场的轴匀速转动，产生交变电流。已知线圈面积S=0.02m²，匝数N=50匝，磁感应强度B=0.4T，转速n=3000r/min。\n\n(1) 求感应电动势的最大值；\n(2) 求感应电动势的有效值；\n(3) 从线圈平面垂直磁场开始计时，写出感应电动势的瞬时值表达式；\n(4) 求t=1/600s时的感应电动势。",
        "solution_steps": [
            {
                "step": 1,
                "title": "求最大值",
                "content": "先求角速度，再用公式",
                "formula": "ω = 2πn/60 = 100π rad/s\nEm = NBSω = 50×0.4×0.02×100π = 40π V",
                "result": "Em = 40π V ≈ 125.7V",
                "keywords": ["最大值", "角速度", "40π", "125"],
                "visual": {"type": "formula", "data": "E_m = NBS\\omega"}
            },
            {
                "step": 2,
                "title": "求有效值",
                "content": "有效值是最大值除以根号2",
                "formula": "E = Em/√2 = 40π/√2 = 20√2π V ≈ 88.9V",
                "result": "E ≈ 88.9V",
                "keywords": ["有效值", "根号2", "88"],
                "visual": {"type": "formula", "data": "E = E_m/\\sqrt{2}"}
            },
            {
                "step": 3,
                "title": "写表达式",
                "content": "从垂直位置开始，磁通量最大，用sin",
                "formula": "e = Em·sin(ωt) = 40πsin(100πt) V",
                "result": "e = 40πsin(100πt) V",
                "keywords": ["表达式", "sin", "正弦", "100π"],
                "visual": {"type": "graph", "data": "sine wave"}
            },
            {
                "step": 4,
                "title": "求特定时刻的值",
                "content": "代入t=1/600s",
                "formula": "e = 40πsin(100π×1/600) = 40πsin(π/6) = 20π V",
                "result": "e = 20π V ≈ 62.8V",
                "keywords": ["代入", "π/6", "62", "20π"],
                "visual": {"type": "calculation", "data": "sin(π/6) = 0.5"}
            }
        ],
        "answer": "(1) Em ≈ 125.7V\n(2) E ≈ 88.9V\n(3) e = 40πsin(100πt) V\n(4) e ≈ 62.8V",
        "common_errors": [
            {"pattern": ["cos"], "type": "起始位置判断错误", "hint": "从垂直位置开始，磁通量最大但变化率为0，应该用sin"},
            {"pattern": ["4π"], "type": "忘记乘匝数", "hint": "别忘了乘以匝数N=50"},
        ],
        "key_concepts": ["交流电产生", "有效值", "瞬时值"]
    },
    # 更多物理题...
    {
        "id": 6,
        "year": 2024,
        "region": "上海",
        "subject": "数学",
        "type": "解答题",
        "tags": ["函数", "导数", "极值"],
        "difficulty": "中等",
        "question": "设函数f(x) = x³ - 3x² + 1。\n(1) 求f(x)的单调区间；\n(2) 求f(x)的极值；\n(3) 若方程f(x) = m有三个不同的实根，求m的取值范围。",
        "solution_steps": [
            {
                "step": 1,
                "title": "求单调区间",
                "content": "对f(x)求导，分析导数符号",
                "formula": "f'(x) = 3x² - 6x = 3x(x-2)\n令f'(x) = 0，得x = 0或x = 2",
                "result": "单增：(-∞,0)∪(2,+∞)；单减：(0,2)",
                "keywords": ["导数", "单调", "增", "减"],
                "visual": {"type": "graph", "data": "cubic function with local max at 0, min at 2"}
            },
            {
                "step": 2,
                "title": "求极值",
                "content": "代入极值点求函数值",
                "formula": "f(0) = 1（极大值）\nf(2) = 8 - 12 + 1 = -3（极小值）",
                "result": "极大值1，极小值-3",
                "keywords": ["极大", "极小", "1", "-3"],
                "visual": {"type": "graph", "data": "mark (0,1) and (2,-3)"}
            },
            {
                "step": 3,
                "title": "求m的范围",
                "content": "三个实根意味着y=m与曲线有三个交点",
                "formula": "需要：极小值 < m < 极大值",
                "result": "-3 < m < 1",
                "keywords": ["三个根", "范围", "-3", "1"],
                "visual": {"type": "graph", "data": "horizontal line between -3 and 1"}
            }
        ],
        "answer": "(1) 单增：(-∞,0)∪(2,+∞)；单减：(0,2)\n(2) 极大值1，极小值-3\n(3) -3 < m < 1",
        "common_errors": [
            {"pattern": ["≤", "≥"], "type": "边界条件错误", "hint": "三个不同实根，m不能等于极值"},
        ],
        "key_concepts": ["导数与单调性", "极值", "函数图像"]
    },
]

# ============================================
# 学习记录管理
# ============================================

def get_learning_records():
    return load_json(LEARNING_RECORDS_FILE, [])

def save_learning_record(record):
    records = get_learning_records()
    record['id'] = len(records) + 1
    record['timestamp'] = datetime.now().isoformat()
    records.append(record)
    save_json(LEARNING_RECORDS_FILE, records)
    return record

# ============================================
# 认知诊断分析系统
# ============================================

# 错误归因类别
ERROR_ATTRIBUTION = {
    "计算失误": {
        "keywords": ["计算错误", "算错", "运算", "数值"],
        "description": "在数学运算过程中出现的错误",
        "advice": "建议：做题时分步计算，重要步骤验算"
    },
    "概念不清": {
        "keywords": ["概念", "定义", "理解错误", "混淆", "公式错误", "忘记"],
        "description": "对基础概念或公式理解不准确",
        "advice": "建议：回归课本，整理核心概念和公式"
    },
    "审题问题": {
        "keywords": ["审题", "漏看", "条件", "题意", "起始位置"],
        "description": "没有准确理解题目条件或要求",
        "advice": "建议：养成画图标注的习惯，圈出关键条件"
    },
    "方法选择": {
        "keywords": ["方法", "思路", "顺序", "步骤"],
        "description": "解题方法或步骤顺序选择不当",
        "advice": "建议：多总结题型，建立解题模板"
    },
    "知识迁移": {
        "keywords": ["应用", "迁移", "变形", "综合"],
        "description": "难以将知识应用到新情境",
        "advice": "建议：多做变式练习，总结同类题型"
    }
}

# 思维模式类型
THINKING_PATTERNS = {
    "直觉型": {
        "traits": ["快速作答", "跳步骤", "依赖直觉"],
        "strength": "反应快，适合简单题",
        "weakness": "容易粗心，复杂题易出错",
        "advice": "建议放慢节奏，养成分步书写习惯"
    },
    "分析型": {
        "traits": ["步骤清晰", "逻辑严密", "耗时较长"],
        "strength": "准确率高，解题规范",
        "weakness": "速度偏慢，需要提升效率",
        "advice": "可以适当简化中间步骤，提升速度"
    },
    "试错型": {
        "traits": ["多次尝试", "逐步调整", "错误较多"],
        "strength": "不怕犯错，善于探索",
        "weakness": "效率较低，需要方法指导",
        "advice": "先分析再动手，减少盲目尝试"
    },
    "记忆型": {
        "traits": ["依赖公式", "套用模板", "灵活性弱"],
        "strength": "基础题稳定",
        "weakness": "遇到新题型容易卡住",
        "advice": "理解公式推导过程，提升灵活性"
    }
}

# 学习风格类型
LEARNING_STYLES = {
    "视觉型": {
        "indicators": ["图形", "图像", "画图", "示意图"],
        "description": "通过图像和视觉信息学习效果最好",
        "strategy": "多用思维导图、画图辅助理解"
    },
    "逻辑型": {
        "indicators": ["推导", "证明", "逻辑", "分析"],
        "description": "喜欢通过逻辑推理来理解知识",
        "strategy": "注重公式推导过程，建立知识体系"
    },
    "实践型": {
        "indicators": ["练习", "做题", "实验", "尝试"],
        "description": "通过动手实践来加深理解",
        "strategy": "多做题巩固，从错题中学习"
    },
    "反思型": {
        "indicators": ["总结", "归纳", "回顾", "反思"],
        "description": "善于从经验中总结规律",
        "strategy": "建立错题本，定期复习总结"
    }
}

def analyze_cognitive_diagnosis(user_id=None):
    """完整的认知诊断分析"""
    records = get_learning_records()
    if user_id:
        records = [r for r in records if r.get('user_id') == user_id]
    
    if not records:
        return {"has_data": False, "message": "暂无学习记录，完成一些练习后再来看分析吧！"}
    
    diagnosis = {
        "has_data": True,
        "basic_stats": {},
        "error_attribution": {},
        "thinking_pattern": {},
        "learning_style": {},
        "knowledge_mastery": {},
        "recommendations": [],
        "improvement_plan": []
    }
    
    # ========== 1. 基础数据统计 ==========
    total_questions = len(records)
    total_steps = sum(r.get('total_steps', 0) for r in records)
    completed_steps = sum(r.get('steps_completed', 0) for r in records)
    total_errors = sum(len(r.get('errors', [])) for r in records)
    total_duration = sum(r.get('duration', 0) for r in records)
    
    # 按知识点统计
    tag_stats = {}
    for r in records:
        for tag in r.get('tags', []):
            if tag not in tag_stats:
                tag_stats[tag] = {'total': 0, 'completed': 0, 'errors': 0, 'durations': []}
            tag_stats[tag]['total'] += r.get('total_steps', 0)
            tag_stats[tag]['completed'] += r.get('steps_completed', 0)
            tag_stats[tag]['errors'] += len(r.get('errors', []))
            tag_stats[tag]['durations'].append(r.get('duration', 0))
    
    # 计算正确率和错误率最高的知识点
    tag_accuracy = []
    for tag, data in tag_stats.items():
        if data['total'] > 0:
            accuracy = data['completed'] / data['total'] * 100
            error_rate = data['errors'] / max(len([r for r in records if tag in r.get('tags', [])]), 1)
            avg_duration = sum(data['durations']) / len(data['durations']) if data['durations'] else 0
            tag_accuracy.append({
                'tag': tag,
                'accuracy': round(accuracy, 1),
                'error_rate': round(error_rate, 2),
                'practice_count': len([r for r in records if tag in r.get('tags', [])]),
                'avg_duration': round(avg_duration, 1)
            })
    
    tag_accuracy.sort(key=lambda x: x['accuracy'])
    
    diagnosis['basic_stats'] = {
        'total_questions': total_questions,
        'total_steps': total_steps,
        'completed_steps': completed_steps,
        'overall_accuracy': round(completed_steps / total_steps * 100, 1) if total_steps > 0 else 0,
        'total_errors': total_errors,
        'avg_errors_per_question': round(total_errors / total_questions, 2) if total_questions > 0 else 0,
        'total_duration': total_duration,
        'avg_duration': round(total_duration / total_questions, 1) if total_questions > 0 else 0,
        'weakest_tags': tag_accuracy[:3] if tag_accuracy else [],
        'strongest_tags': tag_accuracy[-3:][::-1] if len(tag_accuracy) >= 3 else tag_accuracy[::-1],
        'all_tags': tag_accuracy
    }
    
    # ========== 2. 错误归因分析 ==========
    all_errors = []
    for r in records:
        for err in r.get('errors', []):
            all_errors.append({
                'type': err.get('type', ''),
                'input': err.get('input', ''),
                'tags': r.get('tags', []),
                'question_id': r.get('question_id')
            })
    
    # 对错误进行归因分类
    attribution_counts = {cat: 0 for cat in ERROR_ATTRIBUTION.keys()}
    attribution_examples = {cat: [] for cat in ERROR_ATTRIBUTION.keys()}
    
    for err in all_errors:
        err_type = err['type'].lower()
        attributed = False
        for cat, info in ERROR_ATTRIBUTION.items():
            if any(kw in err_type for kw in info['keywords']):
                attribution_counts[cat] += 1
                if len(attribution_examples[cat]) < 3:
                    attribution_examples[cat].append(err['type'])
                attributed = True
                break
        if not attributed:
            # 默认归类
            if '错' in err_type or '误' in err_type:
                attribution_counts['计算失误'] += 1
            else:
                attribution_counts['概念不清'] += 1
    
    # 计算各归因类别的占比
    total_attributed = sum(attribution_counts.values())
    diagnosis['error_attribution'] = {
        'total_errors': len(all_errors),
        'categories': []
    }
    
    for cat, count in sorted(attribution_counts.items(), key=lambda x: -x[1]):
        if count > 0:
            diagnosis['error_attribution']['categories'].append({
                'name': cat,
                'count': count,
                'percentage': round(count / total_attributed * 100, 1) if total_attributed > 0 else 0,
                'description': ERROR_ATTRIBUTION[cat]['description'],
                'advice': ERROR_ATTRIBUTION[cat]['advice'],
                'examples': attribution_examples[cat]
            })
    
    # ========== 3. 思维模式分析 ==========
    # 基于答题特征判断思维模式
    thinking_scores = {pattern: 0 for pattern in THINKING_PATTERNS.keys()}
    
    # 分析答题速度
    avg_duration = diagnosis['basic_stats']['avg_duration']
    if avg_duration < 60:  # 快速作答
        thinking_scores['直觉型'] += 3
    elif avg_duration > 180:  # 耗时较长
        thinking_scores['分析型'] += 3
    else:
        thinking_scores['分析型'] += 1
        thinking_scores['直觉型'] += 1
    
    # 分析错误次数
    avg_errors = diagnosis['basic_stats']['avg_errors_per_question']
    if avg_errors > 2:
        thinking_scores['试错型'] += 3
    elif avg_errors < 0.5:
        thinking_scores['分析型'] += 2
    
    # 分析完成率
    accuracy = diagnosis['basic_stats']['overall_accuracy']
    if accuracy > 80:
        thinking_scores['分析型'] += 2
    elif accuracy < 50:
        thinking_scores['试错型'] += 2
    
    # 分析错误类型判断是否依赖记忆
    if attribution_counts.get('概念不清', 0) > total_attributed * 0.3:
        thinking_scores['记忆型'] += 2
    
    # 确定主要思维模式
    primary_pattern = max(thinking_scores.items(), key=lambda x: x[1])[0]
    secondary_patterns = [p for p, s in sorted(thinking_scores.items(), key=lambda x: -x[1])[1:3] if s > 0]
    
    diagnosis['thinking_pattern'] = {
        'primary': primary_pattern,
        'primary_info': THINKING_PATTERNS[primary_pattern],
        'secondary': secondary_patterns,
        'scores': thinking_scores,
        'analysis': f"你的主要思维模式是【{primary_pattern}】。{THINKING_PATTERNS[primary_pattern]['strength']}，但{THINKING_PATTERNS[primary_pattern]['weakness']}。"
    }
    
    # ========== 4. 学习风格分析 ==========
    # 这里基于简单的规则，实际应用中可以结合更多行为数据
    style_scores = {style: 0 for style in LEARNING_STYLES.keys()}
    
    # 基于答题特征推断
    if avg_errors < 1 and accuracy > 70:
        style_scores['逻辑型'] += 2
    if total_questions > 5:
        style_scores['实践型'] += 2
    if avg_duration > 120:
        style_scores['反思型'] += 1
    
    # 基于错误类型推断
    if attribution_counts.get('审题问题', 0) < total_attributed * 0.1:
        style_scores['视觉型'] += 1
    if attribution_counts.get('方法选择', 0) < total_attributed * 0.1:
        style_scores['逻辑型'] += 1
    
    primary_style = max(style_scores.items(), key=lambda x: x[1])[0]
    
    diagnosis['learning_style'] = {
        'primary': primary_style,
        'info': LEARNING_STYLES[primary_style],
        'scores': style_scores,
        'description': LEARNING_STYLES[primary_style]['description'],
        'strategy': LEARNING_STYLES[primary_style]['strategy']
    }
    
    # ========== 5. 知识掌握度分析 ==========
    mastery_levels = []
    for tag_data in tag_accuracy:
        if tag_data['accuracy'] >= 80:
            level = "掌握"
            color = "green"
        elif tag_data['accuracy'] >= 60:
            level = "熟悉"
            color = "blue"
        elif tag_data['accuracy'] >= 40:
            level = "了解"
            color = "yellow"
        else:
            level = "薄弱"
            color = "red"
        
        mastery_levels.append({
            **tag_data,
            'level': level,
            'color': color
        })
    
    diagnosis['knowledge_mastery'] = {
        'summary': {
            'mastered': len([m for m in mastery_levels if m['level'] == '掌握']),
            'familiar': len([m for m in mastery_levels if m['level'] == '熟悉']),
            'known': len([m for m in mastery_levels if m['level'] == '了解']),
            'weak': len([m for m in mastery_levels if m['level'] == '薄弱'])
        },
        'details': mastery_levels
    }
    
    # ========== 6. 综合建议 ==========
    recommendations = []
    
    # 基于薄弱知识点的建议
    weak_tags = [t['tag'] for t in mastery_levels if t['level'] == '薄弱']
    if weak_tags:
        recommendations.append({
            'type': 'knowledge',
            'priority': 'high',
            'title': '知识薄弱项',
            'content': f"以下知识点需要重点加强：{', '.join(weak_tags[:3])}",
            'action': '建议回归课本复习相关概念，再进行针对性练习'
        })
    
    # 基于错误归因的建议
    if diagnosis['error_attribution']['categories']:
        top_error = diagnosis['error_attribution']['categories'][0]
        recommendations.append({
            'type': 'error',
            'priority': 'high',
            'title': f"主要问题：{top_error['name']}",
            'content': f"{top_error['description']}（占比{top_error['percentage']}%）",
            'action': top_error['advice']
        })
    
    # 基于思维模式的建议
    recommendations.append({
        'type': 'thinking',
        'priority': 'medium',
        'title': '思维模式优化',
        'content': diagnosis['thinking_pattern']['analysis'],
        'action': THINKING_PATTERNS[primary_pattern]['advice']
    })
    
    # 基于学习风格的建议
    recommendations.append({
        'type': 'style',
        'priority': 'low',
        'title': '学习策略建议',
        'content': f"你是{primary_style}学习者，{LEARNING_STYLES[primary_style]['description']}",
        'action': LEARNING_STYLES[primary_style]['strategy']
    })
    
    diagnosis['recommendations'] = recommendations
    
    # ========== 7. 改进计划 ==========
    improvement_plan = []
    
    # 短期计划（1周）
    if weak_tags:
        improvement_plan.append({
            'period': '本周',
            'goals': [
                f"集中复习{weak_tags[0] if weak_tags else '薄弱知识点'}的基础概念",
                "每天完成2-3道相关练习题",
                "整理错题，分析错误原因"
            ]
        })
    
    # 中期计划（1月）
    improvement_plan.append({
        'period': '本月',
        'goals': [
            "系统梳理本章知识框架",
            "完成至少20道综合练习",
            "建立错题本并定期复习"
        ]
    })
    
    diagnosis['improvement_plan'] = improvement_plan
    
    return diagnosis

def analyze_weakness(user_id=None):
    """分析学生薄弱项（简化版，保持兼容）"""
    diagnosis = analyze_cognitive_diagnosis(user_id)
    
    if not diagnosis.get('has_data'):
        return {"message": "暂无学习记录"}
    
    # 转换为原来的格式
    return {
        "total_questions": diagnosis['basic_stats']['total_questions'],
        "by_tag": {t['tag']: {'total': t['practice_count'], 'errors': int(t['error_rate'] * t['practice_count'])} 
                  for t in diagnosis['basic_stats'].get('all_tags', [])},
        "by_error_type": {cat['name']: cat['count'] for cat in diagnosis['error_attribution'].get('categories', [])},
        "weak_areas": [{'tag': t['tag'], 'completion_rate': t['accuracy'], 'error_rate': t['error_rate'] * 100, 'count': t['practice_count']} 
                      for t in diagnosis['basic_stats'].get('weakest_tags', [])],
        "strong_areas": [{'tag': t['tag'], 'completion_rate': t['accuracy'], 'count': t['practice_count']} 
                        for t in diagnosis['basic_stats'].get('strongest_tags', [])],
        "recommendations": [r['content'] for r in diagnosis.get('recommendations', [])]
    }

# ============================================
# 智能检索
# ============================================

def parse_query(query):
    filters = {"years": [], "regions": [], "subjects": [], "tags": [], "types": [], "difficulties": []}
    
    # 年份
    year_match = re.search(r'近\s*(\d+)\s*年', query)
    if year_match:
        years_back = int(year_match.group(1))
        current_year = datetime.now().year
        filters["years"] = list(range(current_year - years_back + 1, current_year + 1))
    
    year_specific = re.findall(r'20\d{2}', query)
    if year_specific:
        filters["years"].extend([int(y) for y in year_specific])
    
    # 地区
    for region in ["上海", "北京", "全国", "江苏", "浙江"]:
        if region in query:
            filters["regions"].append(region)
    
    # 科目
    for subj in ["物理", "化学", "数学", "生物"]:
        if subj in query:
            filters["subjects"].append(subj)
    
    # 知识点
    all_tags = ["电磁感应", "力学", "牛顿定律", "能量守恒", "动量", "电场", "磁场", 
                "法拉第", "楞次定律", "安培力", "自感", "交流电", "函数", "导数", "极值", "三角函数"]
    for tag in all_tags:
        if tag in query:
            filters["tags"].append(tag)
    
    return filters

def search_questions(filters):
    results = []
    for q in QUESTION_DATABASE:
        if filters["years"] and q["year"] not in filters["years"]:
            continue
        if filters["regions"] and q["region"] not in filters["regions"]:
            continue
        if filters["subjects"] and q["subject"] not in filters["subjects"]:
            continue
        if filters["tags"] and not any(tag in q["tags"] for tag in filters["tags"]):
            continue
        results.append(q)
    return results

# ============================================
# AI辅导分析
# ============================================

def analyze_student_input(question_id, student_input, current_step=0):
    """分析学生输入，返回反馈"""
    question = next((q for q in QUESTION_DATABASE if q['id'] == question_id), None)
    if not question:
        return {"type": "error", "message": "题目不存在"}
    
    steps = question.get('solution_steps', [])
    common_errors = question.get('common_errors', [])
    
    # 检查常见错误
    for error in common_errors:
        patterns = error.get('patterns') or error.get('pattern') or []
        for pattern in patterns:
            if pattern.lower() in student_input.lower():
                return {
                    "type": "correction",
                    "error_type": error['type'],
                    "message": error['hint'],
                    "board": {
                        "type": "error",
                        "content": student_input,
                        "note": error['type']
                    }
                }
    
    # 检查是否匹配当前步骤
    if current_step < len(steps):
        step = steps[current_step]
        keywords = step.get('keywords', [])
        
        # 检查关键词匹配
        matched = sum(1 for kw in keywords if kw.lower() in student_input.lower())
        if matched >= len(keywords) * 0.3:  # 30%关键词匹配
            return {
                "type": "correct",
                "step": current_step + 1,
                "message": f"很好！{step['title']}做对了。",
                "board": {
                    "type": "step",
                    "title": step['title'],
                    "content": step['content'],
                    "formula": step['formula'],
                    "result": step['result'],
                    "visual": step.get('visual')
                },
                "next_hint": steps[current_step + 1]['title'] if current_step + 1 < len(steps) else None
            }
    
    # 无法识别，给引导
    if current_step < len(steps):
        step = steps[current_step]
        return {
            "type": "guide",
            "message": f"我们来看{step['title']}。{step['content'][:50]}...",
            "hint": step['content'],
            "board": {
                "type": "thinking",
                "content": student_input
            }
        }
    
    return {"type": "complete", "message": "这道题已经完成了！"}

# ============================================
# 路由
# ============================================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/practice/<int:question_id>')
def practice(question_id):
    question = next((q for q in QUESTION_DATABASE if q['id'] == question_id), None)
    if not question:
        return "题目不存在", 404
    return render_template('practice.html', question=question)

@app.route('/analysis')
def analysis():
    return render_template('analysis.html')

@app.route('/api/search', methods=['POST'])
def api_search():
    data = request.json
    query = data.get('query', '')
    filters = parse_query(query)
    results = search_questions(filters)
    
    # 生成文档
    doc = f"# 题目整理报告\n\n查询：{query}\n\n共找到 **{len(results)}** 道题目\n\n---\n\n"
    for i, q in enumerate(results, 1):
        doc += f"### 题目 {i}\n\n"
        doc += f"**{q['year']}年 {q['region']} {q['subject']} - {', '.join(q['tags'])}**\n\n"
        doc += f"{q['question']}\n\n"
        doc += f"**答案**\n\n{q['answer']}\n\n---\n\n"
    
    return jsonify({
        'success': True,
        'query': query,
        'filters': filters,
        'count': len(results),
        'questions': results,
        'document': doc
    })

@app.route('/api/questions')
def api_questions():
    return jsonify(QUESTION_DATABASE)

@app.route('/api/questions/<int:qid>')
def api_question_detail(qid):
    q = next((q for q in QUESTION_DATABASE if q['id'] == qid), None)
    if q:
        return jsonify(q)
    return jsonify({'error': 'Not found'}), 404

@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """分析学生输入"""
    data = request.json
    question_id = data.get('question_id')
    student_input = data.get('input', '')
    current_step = data.get('current_step', 0)
    
    result = analyze_student_input(question_id, student_input, current_step)
    return jsonify(result)

@app.route('/api/learning_record', methods=['POST'])
def api_save_record():
    """保存学习记录"""
    data = request.json
    record = save_learning_record(data)
    return jsonify(record)

@app.route('/api/weakness')
def api_weakness():
    """获取薄弱项分析"""
    user_id = request.args.get('user_id')
    stats = analyze_weakness(user_id)
    return jsonify(stats)

@app.route('/api/cognitive_diagnosis')
def api_cognitive_diagnosis():
    """获取完整的认知诊断分析"""
    user_id = request.args.get('user_id')
    diagnosis = analyze_cognitive_diagnosis(user_id)
    return jsonify(diagnosis)

@app.route('/diagnosis')
def diagnosis_page():
    """认知诊断页面"""
    return render_template('diagnosis.html')

@app.route('/api/stats')
def api_stats():
    """获取统计"""
    subjects = {}
    tags = {}
    for q in QUESTION_DATABASE:
        subjects[q['subject']] = subjects.get(q['subject'], 0) + 1
        for tag in q['tags']:
            tags[tag] = tags.get(tag, 0) + 1
    
    return jsonify({
        'total': len(QUESTION_DATABASE),
        'subjects': subjects,
        'tags': dict(sorted(tags.items(), key=lambda x: -x[1])[:10])
    })

# ============================================
# 社区功能 API
# ============================================

@app.route('/community')
def community_page():
    """社区页面"""
    return render_template('community.html')

@app.route('/api/community/stats/<int:question_id>')
def api_community_stats(question_id):
    """获取题目的社区统计数据"""
    stats = QUESTION_COMMUNITY_STATS.get(question_id, {
        "total_attempts": 0,
        "success_rate": 0,
        "avg_duration": 0,
        "difficulty_rating": 0,
        "step_stats": [],
        "method_distribution": [],
        "similar_users": 0
    })
    return jsonify(stats)

@app.route('/api/community/posts')
def api_community_posts():
    """获取社区帖子（思路分享）"""
    question_id = request.args.get('question_id', type=int)
    posts = load_json(COMMUNITY_POSTS_FILE, [])
    
    if question_id:
        posts = [p for p in posts if p['question_id'] == question_id]
    
    return jsonify(posts)

@app.route('/api/community/posts', methods=['POST'])
def api_create_post():
    """创建新帖子"""
    data = request.json
    posts = load_json(COMMUNITY_POSTS_FILE, [])
    
    new_post = {
        "id": len(posts) + 1,
        "question_id": data.get('question_id'),
        "user": data.get('user', '匿名用户'),
        "avatar": data.get('avatar', '👤'),
        "title": data.get('title'),
        "content": data.get('content'),
        "steps": data.get('steps', []),
        "likes": 0,
        "comments": 0,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "is_verified": False
    }
    
    posts.append(new_post)
    save_json(COMMUNITY_POSTS_FILE, posts)
    return jsonify(new_post)

@app.route('/api/community/helps')
def api_help_requests():
    """获取求助帖子"""
    question_id = request.args.get('question_id', type=int)
    status = request.args.get('status')
    helps = load_json(HELP_REQUESTS_FILE, [])
    
    if question_id:
        helps = [h for h in helps if h['question_id'] == question_id]
    if status:
        helps = [h for h in helps if h['status'] == status]
    
    return jsonify(helps)

@app.route('/api/community/helps', methods=['POST'])
def api_create_help():
    """创建求助帖子"""
    data = request.json
    helps = load_json(HELP_REQUESTS_FILE, [])
    
    new_help = {
        "id": len(helps) + 1,
        "question_id": data.get('question_id'),
        "user": data.get('user', '匿名用户'),
        "avatar": data.get('avatar', '😰'),
        "title": data.get('title'),
        "content": data.get('content'),
        "status": "pending",
        "replies": [],
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    helps.append(new_help)
    save_json(HELP_REQUESTS_FILE, helps)
    return jsonify(new_help)

@app.route('/api/community/helps/<int:help_id>/reply', methods=['POST'])
def api_reply_help(help_id):
    """回复求助帖子"""
    data = request.json
    helps = load_json(HELP_REQUESTS_FILE, [])
    
    for h in helps:
        if h['id'] == help_id:
            reply = {
                "user": data.get('user', '热心网友'),
                "avatar": data.get('avatar', '🎓'),
                "content": data.get('content'),
                "likes": 0,
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "is_best": False
            }
            h['replies'].append(reply)
            h['status'] = 'answered'
            save_json(HELP_REQUESTS_FILE, helps)
            return jsonify(reply)
    
    return jsonify({"error": "Help request not found"}), 404

if __name__ == '__main__':
    app.run(debug=True, port=5000)
