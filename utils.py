from config import *
from db_gongfa import GONGFA_DB
from db_shentong import SHENTONG_DB
from db_weapon import WEAPON_DB
from db_armor import ARMOR_DB
from db_items import PILL_DB, CONSUMABLE_DB, MATERIAL_DB

def fmt_num(n):
    n = int(n)
    if n >= 1e8: return f"{n/1e8:.2f}亿"
    elif n >= 1e4: return f"{n/1e4:.1f}万"
    return str(n)

def show_realm_list():
    msg = "🌌【境界总览】\n━━━━━━━━\n📗 正统道途：\n"
    for r in MAIN_PATH_START:
        c = REALM_CONFIG[r]; msg += f" {r}|需{fmt_num(c[0])}|率{int(c[1]*100)}%|{c[2]}\n"
    msg += "\n📘 原著后线：\n"
    for r in ORTHODOX_PATH:
        c = REALM_CONFIG[r]; msg += f" {r}|需{fmt_num(c[0])}|率{int(c[1]*100)}%|{c[2]}\n"
    msg += "\n📙 四道分支(至尊后选)：\n"
    for pn, pl in BRANCH_PATHS.items():
        msg += f"【{pn}】{pl[0]}→{pl[-1]}\n"
    msg += "\n📕 终极：祭道境→祭道之上\n⚠至尊巅峰渡劫后选道途！分支顶点=仙帝战力"
    return msg

def show_branch_detail(path_name):
    if path_name not in BRANCH_PATHS: return "❌ 无此道途，可选：仙道/魔道/妖道/人道"
    msg = f"🌌【{path_name}·境界详情】\n━━━━━━━━\n"
    for r in BRANCH_PATHS[path_name]:
        c = REALM_CONFIG[r]; msg += f" {r}|需{fmt_num(c[0])}|率{int(c[1]*100)}%|{c[2]}\n"
    return msg

def show_gongfa_list(tier=None):
    msg = "📖【功法总览】\n━━━━━━━━\n"
    tiers = ["祭级", "仙级", "帝级", "圣级", "天级", "地级", "玄级", "黄级", "凡级"]
    for t in tiers:
        if tier and t != tier: continue
        items = [(n, d) for n, d in GONGFA_DB.items() if d[0] == t]
        if not items: continue
        msg += f"\n🔸{t}：\n"
        for n, d in items:
            msg += f" 【{n}】攻+{d[1]}%|修+{d[2]}%|{d[3]}|{d[4]}|{d[5]}\n"
    return msg

def show_shentong_list(tier=None):
    msg = "⚡【神通·宝术总览】\n━━━━━━━━\n"
    tiers = ["祭级", "仙级", "帝级", "圣级", "天级", "地级", "玄级", "黄级", "凡级"]
    for t in tiers:
        if tier and t != tier: continue
        items = [(n, d) for n, d in SHENTONG_DB.items() if d[0] == t]
        if not items: continue
        msg += f"\n🔸{t}：\n"
        for n, d in items:
            msg += f" 【{n}】战力+{fmt_num(d[1])}|{d[3]}|{d[4]}|{d[2]}\n"
    return msg

def show_weapon_list(tier=None):
    msg = "⚔️【兵器·法宝总览】\n━━━━━━━━\n"
    tiers = ["祭级", "仙级", "帝级", "圣级", "天级", "地级", "玄级", "黄级", "凡级"]
    for t in tiers:
        if tier and t != tier: continue
        items = [(n, d) for n, d in WEAPON_DB.items() if d[0] == t]
        if not items: continue
        msg += f"\n🔸{t}：\n"
        for n, d in items:
            msg += f" 【{n}】攻{fmt_num(d[1])}|暴{d[2]}%|{d[3]}|{d[4]}|{d[5]}\n"
    return msg

def show_armor_list(tier=None):
    msg = "🛡【防具·战甲总览】\n━━━━━━━━\n"
    tiers = ["祭级", "仙级", "帝级", "圣级", "天级", "地级", "玄级", "黄级", "凡级"]
    for t in tiers:
        if tier and t != tier: continue
        items = [(n, d) for n, d in ARMOR_DB.items() if d[0] == t]
        if not items: continue
        msg += f"\n🔸{t}：\n"
        for n, d in items:
            msg += f" 【{n}】防{fmt_num(d[1])}|血+{fmt_num(d[2])}|{d[3]}|{d[4]}|{d[5]}\n"
    return msg

def show_pill_list(tier=None):
    msg = "💊【丹药总览】\n━━━━━━━━\n"
    tiers = ["祭级", "仙级", "帝级", "天级", "地级", "玄级", "黄级", "凡级", "特殊"]
    for t in tiers:
        if tier and t != tier: continue
        items = [(n, d) for n, d in PILL_DB.items() if d[0] == t]
        if not items: continue
        msg += f"\n🔸{t}：\n"
        for n, d in items:
            msg += f" 【{n}】{d[1]}+{d[2]}|毒+{d[3]}%|限{d[4]}次|{d[5]}|{d[6]}|{d[7]}\n"
    return msg

def show_consumable_list():
    msg = "📜【符箓消耗品总览】\n━━━━━━━━\n"
    for n, d in CONSUMABLE_DB.items():
        msg += f" 【{n}】{d[0]}|{d[2]}|{d[3]}|{d[1]}\n"
    return msg

def show_material_list():
    msg = "🌿【灵草材料总览】\n━━━━━━━━\n"
    for n, d in MATERIAL_DB.items():
        msg += f" 【{n}】{d[0]}|{d[2]}|{d[1]}\n"
    return msg

def show_physique_list():
    msg = "🧬【体质总览】\n━━━━━━━━\n"
    for n, d in PHYSIQUES.items():
        msg += f" 【{n}】倍率:{d['mult']}倍|{d['desc']}\n"
    return msg

GUIDE_TEXT = """
🌟【修仙世界·新手引导】🌟
━━━━━━━━━━━━━━
📌 第一步：踏入仙途
  发送【我要修仙】觉醒随机体质
📌 第二步：日常修炼
  📌 第二步：日常修炼
  【签到】每日获修为+灵石(1万~10万)+随机物品
  💰灵石用途：修炼突破/商店购买/拍卖竞价
  【闭关】开始挂机修炼
  【出关】结算闭关修为
📌 第三步：提升境界
  【磨练】小境界突破(每日3次)
  【突破】巅峰后触发渡劫
  【抗劫】渡劫中反复发送
📌 第四步：探索获取
  【秘境】随机获得功法/神通/兵器/防具/丹药/材料
  【帝关】获战功+战力+高级掉落
  【种地 0】种植药材(0-2号田)
  【收获 0】收获成熟药材
📌 第五步：炼制装备
  【炼制 淬骨丹】消耗材料炼制
  需要：炼丹炉/炼器台+图纸+材料
📌 第六步：交易系统
  【挂店 物品 价格】上架商品
  【买店 ID】购买商品
  【拍卖行】查看拍卖
📌 第七步：社交系统
  【结为道侣 @人】邀请道侣
  【拜师 @人】拜师学艺
  【双修】与道侣双修获修为
📌 第八步：至尊分叉
  至尊境巅峰渡劫后选择道途：
  【选择道途 仙道/魔道/妖道/人道/原著】
━━━━━━━━━━━━━━
📖 查询指令：
  【境界列表】全部境界
  【仙道详情/魔道详情/妖道详情/人道详情】
  【功法列表】【神通列表】
  【兵器列表】【防具列表】
  【丹药列表】【符箓列表】
  【材料列表】【体质列表】
  按品级查：【功法列表 天级】
  【帮助】查看本引导
━━━━━━━━━━━━━━
"""
