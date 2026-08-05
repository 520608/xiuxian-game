import random, time, math, re, string, datetime, logging, traceback

from config import *
from db_gongfa import GONGFA_DB
from db_shentong import SHENTONG_DB
from db_weapon import WEAPON_DB
from db_armor import ARMOR_DB
from db_items import PILL_DB, CONSUMABLE_DB, MATERIAL_DB, CRAFT_RECIPES
from utils import *

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Player:
        def do_temper(self, uid):
        self.uid = uid
        self.name = f"修士{uid[-4:]}"
        self.physique = None
        self.realm = "搬血境"
        self.sub_realm = 0
        self.path = "凡途"
        self.choosing_path = False
        self.exp = 0
        self.stones = 5000
        self.merit = 1000
        self.cp = 500
        self.hp = 1000
        self.max_hp = 1000
        self.toxicity = 0
        self.seclusion = False
        self.sec_start = 0
        self.trib = None
        self.partner = None
        self.master = None
        self.apprentices = []
        self.inv = {
            "雷劫液": 0, "下品炼丹炉": 1, "赤焰草种子": 10,
            "破境丹": 2, "粗浅吐纳诀": 1, "凡俗经文": 1,
            "符文术": 1, "凡技": 1, "粗铁刀": 1,
            "粗麻布短衫": 1, "锻骨药丸": 3
        }
        self.pill_used = {}
        self.farm = [None, None, None]
        self.bounty = 5
        self.temper = 3
        self.dailies = {"帝关": 0}
        self.signed = False
        self.last_reset = 0.0
        self.guided = False


class Game:
    def __init__(self):
        self.players = {}
        self.proposals = {}
        self.gifts = {}
        self.shops = {}
        self.shop_id = 1000
        self.auction = {
            "phase": "idle", "next": time.time() + 3600,
            "end": 0, "pending": [], "active": [],
            "log": "拍卖行尚未开拍"
        }

    def gp(self, uid):
        if uid not in self.players:
            self.players[uid] = Player(uid)
        return self.players[uid]

    def tid(self, msg):
        m = re.search(r"<@!(\d+)>", msg)
        return m.group(1) if m else None

    def base(self, p):
        return REALM_CONFIG.get(p.realm, [2000])[0]

    def next_realm(self, p):
        if p.path == "凡途":
            i = MAIN_PATH_START.index(p.realm)
            return MAIN_PATH_START[i + 1] if i + 1 < len(MAIN_PATH_START) else None
        elif p.path == "原著":
            i = ORTHODOX_PATH.index(p.realm)
            return ORTHODOX_PATH[i + 1] if i + 1 < len(ORTHODOX_PATH) else END_PATH[0]
        elif p.path in BRANCH_PATHS:
            pl = BRANCH_PATHS[p.path]
            i = pl.index(p.realm)
            return pl[i + 1] if i + 1 < len(pl) else END_PATH[0]
        elif p.path == "终极":
            i = END_PATH.index(p.realm)
            return END_PATH[i + 1] if i + 1 < len(END_PATH) else None
        return None

    def daily_reset(self, uid):
        p = self.gp(uid)
        now = time.time()
        nd = datetime.datetime.now()
        b = nd.replace(hour=4, minute=0, second=0, microsecond=0)
        bt = b.timestamp() if now >= b.timestamp() else (b - datetime.timedelta(days=1)).timestamp()
        if p.last_reset < bt:
            p.bounty = 5
            p.temper = 3
            p.dailies = {"帝关": 0}
            p.signed = False
            p.last_reset = now

    def get_drop_tier(self, p):
        b = self.base(p)
        if b >= 1e11: return "祭级"
        elif b >= 3e10: return random.choice(["仙级", "帝级"])
        elif b >= 1.2e10: return random.choice(["帝级", "圣级"])
        elif b >= 5e9: return random.choice(["圣级", "天级"])
        elif b >= 8e8: return random.choice(["天级", "地级"])
        elif b >= 7e7: return random.choice(["地级", "玄级"])
        elif b >= 1.2e7: return random.choice(["玄级", "黄级"])
        elif b >= 3e5: return random.choice(["黄级", "玄级"])
        else: return random.choice(["凡级", "黄级"])

    def explore(self, uid):
        p = self.gp(uid)
        tier = self.get_drop_tier(p)
        pool = []
        for n, d in GONGFA_DB.items():
            if d[0] == tier: pool.append(("功法", n))
        for n, d in SHENTONG_DB.items():
            if d[0] == tier: pool.append(("神通", n))
        for n, d in WEAPON_DB.items():
            if d[0] == tier: pool.append(("兵器", n))
        for n, d in ARMOR_DB.items():
            if d[0] == tier: pool.append(("防具", n))
        for n, d in PILL_DB.items():
            if d[0] == tier: pool.append(("丹药", n))
        for n, d in MATERIAL_DB.items():
            if d[0] == tier: pool.append(("材料", n))
        if not pool: pool = [("材料", "赤焰草")]
        cat, item = random.choice(pool)
        p.inv[item] = p.inv.get(item, 0) + 1
        return f"🗺 秘境探索！发现{cat}：【{item}】({tier}) x1"

    def emperor(self, uid):
        p = self.gp(uid)
        if p.seclusion: return "❌ 闭关中"
        merit = random.randint(10, 30) + int(self.base(p) / 1e6)
        p.merit += merit
        p.cp += merit * 10
        tier = self.get_drop_tier(p)
        pool = []
        for n, d in GONGFA_DB.items():
            if d[0] == tier: pool.append(("功法", n))
        for n, d in SHENTONG_DB.items():
            if d[0] == tier: pool.append(("神通", n))
        for n, d in WEAPON_DB.items():
            if d[0] == tier: pool.append(("兵器", n))
        for n, d in ARMOR_DB.items():
            if d[0] == tier: pool.append(("防具", n))
        if not pool: pool = [("材料", "精铁")]
        cat, item = random.choice(pool)
        p.inv[item] = p.inv.get(item, 0) + 1
        return f"🛡 帝关历练！战功+{merit}，战力+{merit*10}\n掉落{cat}：【{item}】({tier})"

    def sign_in(self, uid):
        self.daily_reset(uid)
        p = self.gp(uid)
        if p.signed: return "❌ 今日已签到"
        p.signed = True
        exp_g = int(self.base(p) * random.uniform(0.5, 1.5))
        stone_g = random.randint(10000, 100000)
        p.exp += exp_g
        p.stones += stone_g
        drops = ["赤焰草", "碧水莲", "精铁", "粗制回气散", "锻骨药丸", "安神草丹", "止血草", "凝神草"]
        drop = random.choice(drops)
        p.inv[drop] = p.inv.get(drop, 0) + 1
        return f"📅 签到成功！修为+{fmt_num(exp_g)}，灵石+{fmt_num(stone_g)}\n额外获得：【{drop}】x1"

    def start(self, uid):
        p = self.gp(uid)
        chosen = random.choices(
            list(PHYSIQUES.keys()),
            weights=[PHYSIQUES[n]["weight"] for n in PHYSIQUES], k=1
        )[0]
        if not p.physique:
            p.physique = chosen
            if not p.guided:
                p.guided = True
                return f"🌟 觉醒体质：【{chosen}】\n倍率:{PHYSIQUES[chosen]['mult']}倍\n{PHYSIQUES[chosen]['desc']}\n\n" + GUIDE_TEXT
            return f"🌟 觉醒：【{chosen}】倍率:{PHYSIQUES[chosen]['mult']}倍|{PHYSIQUES[chosen]['desc']}"
        cost = 1000
        if p.stones < cost: return f"❌ 重入仙途需{cost}灵石"
        p.stones -= cost
        p.physique = chosen
        return f"🔄 消耗{cost}灵石重入仙途！\n新体质：【{chosen}】倍率:{PHYSIQUES[chosen]['mult']}倍|{PHYSIQUES[chosen]['desc']}"

    def status(self, uid):
        self.daily_reset(uid)
        p = self.gp(uid)
        bag = ", ".join([f"{k}:{v}" for k, v in p.inv.items() if v > 0])
        farm = [pl['seed'] if pl else '空' for pl in p.farm]
        pn = self.players[p.partner].name if p.partner and p.partner in self.players else '无'
        mn = self.players[p.master].name if p.master and p.master in self.players else '无'
        an = ','.join([self.players[a].name for a in p.apprentices if a in self.players]) or '无'
        return (
            f"📜【{p.name}的修仙档案】\n━━━\n"
            f"🧬体质：{p.physique}|🌌道途：{p.path}\n"
            f"🌈境界：{p.realm}{SUB_REALMS[p.sub_realm]}\n"
            f"🌟修为：{fmt_num(p.exp)}|⚔战力：{fmt_num(p.cp)}|❤气血：{fmt_num(p.hp)}/{fmt_num(p.max_hp)}\n"
            f"💰灵石：{fmt_num(p.stones)}|🎖战功：{p.merit}|☠丹毒：{p.toxicity}%\n"
            f"━━━\n💞道侣：{pn}|👨‍🏫师父：{mn}|👦徒弟：{an}\n"
            f"🌱灵田：{farm}\n🎒背包：{bag}\n"
            f"🗓悬赏:{p.bounty}|磨练:{p.temper}"
        )

    def seclusion_start(self, uid):
        p = self.gp(uid)
        if not p.physique: return "❌ 请先【我要修仙】"
        if p.trib or p.seclusion: return "❌ 当前状态无法闭关"
        p.seclusion = True
        p.sec_start = time.time()
        return "🧘 开始闭关，发送【出关】结算"

    def seclusion_end(self, uid):
        p = self.gp(uid)
        if not p.seclusion: return "❌ 未在闭关"
        sec = time.time() - p.sec_start
        h = int(sec // 3600)
        m = int((sec % 3600) // 60)
        s = int(sec % 60)
        eg = max(1, int(self.base(p) * 0.1 * (sec / 3600) * PHYSIQUES.get(p.physique, {"mult": 1})["mult"]))
        p.exp += eg
        p.seclusion = False
        return f"🧘‍♂️ 出关！闭关{h}时{m}分{s}秒，修为+{fmt_num(eg)}"

    def temper(self, uid):
        self.daily_reset(uid)
        p = self.gp(uid)
        if p.seclusion: return "❌ 闭关中"
        if p.trib: return "⚡ 雷劫中"
        if p.temper <= 0: return "❌ 今日磨练用完"
        if p.sub_realm >= 4: return "❌ 巅峰需渡劫"
        cost = int(self.base(p) * 0.5)
        if p.stones < cost: return f"❌ 灵石不足需{fmt_num(cost)}"
        p.temper -= 1
        p.stones -= cost
        prob = 1.0 if p.physique in ["以身为种", "圆满至尊骨"] else 0.80
        if random.random() <= prob:
            p.sub_realm += 1
            return f"⚔️ 磨练成功！→【{p.realm}{SUB_REALMS[p.sub_realm]}】消耗{fmt_num(cost)}灵石，剩余{p.temper}次"
        return f"💥 磨练失败！消耗{fmt_num(cost)}灵石，剩余{p.temper}次"

    def breakthrough(self, uid):
        p = self.gp(uid)
        if p.seclusion: return "❌ 闭关中"
        if p.trib: return "⚡ 雷劫中请【抗劫】"
        if p.choosing_path: return "❌ 请先【选择道途】"
        if p.path == "终极" and p.realm == "祭道之上" and p.sub_realm == 4:
            return "🌟 你已立于诸天之巅！"
        req = int(self.base(p)) * (p.sub_realm + 1)
        if p.exp < req: return f"❌ 修为不足需{fmt_num(req)}"
        if p.sub_realm < 4:
            p.exp -= req
            p.sub_realm += 1
            return f"🎉 突破至【{p.realm}{SUB_REALMS[p.sub_realm]}】"
        p.trib = {
            "hp": 2000 * math.pow(self.base(p) / 1000, 0.5),
            "atk": 100 * math.pow(self.base(p) / 1000, 0.3),
            "req": req
        }
        if p.realm == "至尊境" and p.path == "凡途":
            p.choosing_path = True
        return "⚡ 雷劫降临！请发送【抗劫】"

    def resist(self, uid):
        p = self.gp(uid)
        if not p.trib: return "❌ 不在雷劫中"
        p.trib["hp"] -= p.cp
        if p.trib["hp"] <= 0:
            if p.choosing_path:
                p.trib = None
                return "🎉 渡劫成功！至尊绝巅！\n请发送：选择道途 [原著/仙道/魔道/妖道/人道]"
            nr = self.next_realm(p)
            if not nr:
                p.trib = None
                return "🌟 渡劫成功，已是最高境界！"
            p.exp -= int(p.trib["req"])
            if nr == "祭道境":
                p.path = "终极"
            p.realm = nr
            p.sub_realm = 0
            liq = random.randint(1, 10)
            p.inv["雷劫液"] = p.inv.get("雷劫液", 0) + liq
            p.trib = None
            return f"🎉 渡劫成功！晋升【{p.realm}】获雷劫液x{liq}"
        p.hp -= int(p.trib["atk"])
        if p.hp <= 0:
            p.exp -= int(p.exp * 0.3)
            p.trib = None
            p.hp = int(p.max_hp * 0.3)
            return "💥 渡劫失败！修为损30%"
        return f"⚔️ 抗劫中...雷劫剩余HP:{fmt_num(p.trib['hp'])}"

    def choose_path(self, uid, pn):
        p = self.gp(uid)
        if not p.choosing_path: return "❌ 当前无需选择道途"
        if pn not in ALL_VALID_PATHS: return "❌ 可选：原著/仙道/魔道/妖道/人道"
        p.path = pn
        if pn == "原著":
            p.realm = "真仙"
        else:
            p.realm = BRANCH_PATHS[pn][0]
        p.sub_realm = 0
        p.choosing_path = False
        return f"🌟 道途已定！踏入【{p.realm}】！"

    def use_liq(self, uid, mode):
        p = self.gp(uid)
        if mode == 1:
            if p.inv.get("雷劫液", 0) < 1: return "❌ 不足1点"
            p.inv["雷劫液"] -= 1
            eg = int(self.base(p) * 0.5)
            p.exp += eg
            return f"💊 消耗1点雷劫液，修为+{fmt_num(eg)}"
        elif mode == 2:
            if not p.trib: return "❌ 仅雷劫中可用"
            if p.inv.get("雷劫液", 0) < 2: return "❌ 不足2点"
            p.inv["雷劫液"] -= 2
            p.hp = p.max_hp
            return "⚡ 消耗2点雷劫液，气血回满！"
    def propose_dl(self, uid, tid):
        p1 = self.gp(uid)
        p2 = self.gp(tid)
        if p1.partner or p2.partner: return "❌ 已有道侣"
        self.proposals[tid] = {"type": "道侣", "from": uid}
        return "💌 已邀约，对方回复【接受道侣 @你】"

    def accept_dl(self, uid, pid):
        pr = self.proposals.get(uid)
        if not pr or pr["from"] != pid: return "❌ 无效邀约"
        p1 = self.gp(uid)
        p2 = self.gp(pid)
        p1.partner = pid
        p2.partner = uid
        del self.proposals[uid]
        return f"🎉 {p1.name}与{p2.name}结为道侣！"

    def dual(self, uid):
        p = self.gp(uid)
        if not p.partner: return "❌ 无道侣"
        pt = self.gp(p.partner)
        avg = (self.base(p) + self.base(pt)) / 2
        eg = int(avg * 0.5 * PHYSIQUES.get(p.physique, {"mult": 1})["mult"])
        p.exp += eg
        return f"💞 双修！修为+{fmt_num(eg)}"

    def propose_ms(self, uid, tid):
        p1 = self.gp(uid)
        p2 = self.gp(tid)
        if self.base(p2) <= self.base(p1): return "❌ 对方境界不足"
        self.proposals[tid] = {"type": "拜师", "from": uid}
        return "🧎 已拜师，对方回复【收徒 @你】"

    def accept_ap(self, uid, pid):
        pr = self.proposals.get(uid)
        if not pr or pr["from"] != pid: return "❌ 无效邀约"
        ms = self.gp(uid)
        ap = self.gp(pid)
        if len(ms.apprentices) >= 3: return "❌ 徒弟满3人"
        ap.master = uid
        ms.apprentices.append(pid)
        del self.proposals[uid]
        return "🎉 收徒成功！"

    def guidance(self, uid):
        p = self.gp(uid)
        if not p.master: return "❌ 无师承"
        ms = self.gp(p.master)
        eg = int(self.base(ms) * 0.05 * PHYSIQUES.get(p.physique, {"mult": 1})["mult"])
        p.exp += eg
        return f"📖 请教获修为{fmt_num(eg)}"

    def gen_gift(self, uid, itype, ival):
        p = self.gp(uid)
        if itype == "灵石":
            try:
                amt = int(ival.strip())
                if p.stones < amt: return "❌ 灵石不足"
                p.stones -= amt
                gc = amt
            except:
                return "❌ 灵石数量必须纯数字"
        else:
            nm = ival.strip()
            if p.inv.get(nm, 0) <= 0: return "❌ 背包无此物"
            p.inv[nm] -= 1
            gc = nm
            itype = "物品"
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        self.gifts[code] = {"type": itype, "content": gc, "expire": time.time() + 600}
        return f"🎁 码：{code}\n📦 {itype}[{gc}]\n⏳ 限时10分钟\n对方发送：领取赠送码 {code}"

    def redeem_gift(self, uid, code):
        p = self.gp(uid)
        code = code.strip().upper()
        if code not in self.gifts: return "❌ 码不存在或已用"
        gd = self.gifts[code]
        if time.time() > gd["expire"]:
            del self.gifts[code]
            return "❌ 已过期"
        if gd["type"] == "灵石":
            p.stones += gd["content"]
            msg = f"灵石+{fmt_num(gd['content'])}"
        else:
            p.inv[gd["content"]] = p.inv.get(gd["content"], 0) + 1
            msg = f"获得【{gd['content']}】"
        del self.gifts[code]
        return f"🎉 领取成功！{msg}"

    def plant(self, uid, idx):
        p = self.gp(uid)
        if idx < 0 or idx > 2: return "❌ 田地编号0-2"
        if p.farm[idx]: return "❌ 已种植"
        if p.inv.get("赤焰草种子", 0) <= 0: return "❌ 没有种子"
        p.inv["赤焰草种子"] -= 1
        p.farm[idx] = {"seed": "赤焰草", "time": time.time(), "grow": 60}
        return f"🌱 第{idx}块田种下赤焰草，60秒后成熟"

    def harvest(self, uid, idx):
        p = self.gp(uid)
        if idx < 0 or idx > 2 or not p.farm[idx]: return "❌ 未种植"
        if time.time() - p.farm[idx]["time"] < p.farm[idx]["grow"]: return "❌ 未成熟"
        crop = p.farm[idx]["seed"]
        p.inv[crop] = p.inv.get(crop, 0) + 1
        p.farm[idx] = None
        return f"🌾 收获【{crop}】x1"

    def craft(self, uid, item):
        p = self.gp(uid)
        r = CRAFT_RECIPES.get(item)
        if not r: return "❌ 无此配方。可炼：" + ", ".join(CRAFT_RECIPES.keys())
        if p.inv.get(r["recipe"], 0) <= 0: return f"❌ 缺图纸【{r['recipe']}】"
        if p.inv.get(r["device"], 0) <= 0: return f"❌ 缺设备【{r['device']}】"
        for mat, num in r["mats"].items():
            if p.inv.get(mat, 0) < num: return f"❌ 材料不足需{mat}x{num}"
        for mat, num in r["mats"].items():
            p.inv[mat] -= num
        rate = 1.0 if p.physique == "混沌道体" else r["rate"]
        if random.random() <= rate:
            p.inv[item] = p.inv.get(item, 0) + 1
            return f"🔥 炼制成功！获【{item}】x1"
        return "💥 炼制失败，材料化为灰烬！"

    def merit_buy(self, uid, item):
        p = self.gp(uid)
        prices = {
            "精铁": 1000, "寒星砂": 1000, "破境丹图纸": 7000,
            "虚空战戟图纸": 2000000, "淬骨丹图纸": 5000, "聚气丹图纸": 800,
            "洗髓丹图纸": 30000, "碧水剑图纸": 20000, "玄铁甲图纸": 2500
        }
        cost = prices.get(item)
        if not cost: return "❌ 战功商店可买：" + ", ".join(prices.keys())
        if p.merit < cost: return "❌ 战功不足"
        p.merit -= cost
        p.inv[item] = p.inv.get(item, 0) + 1
        return f"🎖 兑换成功！获【{item}】"

    def list_shop(self, uid, item, price_s):
        p = self.gp(uid)
        try:
            price = int(price_s)
        except:
            return "❌ 价格纯数字"
        if price < 10000: return "❌ 挂店最低1万灵石"
        if p.inv.get(item, 0) <= 0: return "❌ 背包无此物"
        p.inv[item] -= 1
        sid = self.shop_id
        self.shop_id += 1
        self.shops[sid] = {"seller": uid, "item": item, "price": price}
        return f"🏷 挂店成功！ID:{sid}，价格:{fmt_num(price)}"

    def buy_shop(self, uid, sid_s):
        p = self.gp(uid)
        try:
            sid = int(sid_s)
        except:
            return "❌ ID纯数字"
        sd = self.shops.get(sid)
        if not sd: return "❌ 不存在或已售"
        if p.stones < sd["price"]: return "❌ 灵石不足"
        if sd["seller"] == uid: return "❌ 不能买自己的"
        p.stones -= sd["price"]
        seller = self.gp(sd["seller"])
        seller.stones += sd["price"]
        p.inv[sd["item"]] = p.inv.get(sd["item"], 0) + 1
        del self.shops[sid]
        return f"💰 购买成功！获【{sd['item']}】"

    def check_auc(self):
        now = time.time()
        s = self.auction
        if s["phase"] == "idle" and now >= s["next"]:
            s["phase"] = "active"
            s["end"] = now + 3600
            s["active"] = s["pending"]
            s["pending"] = []
            s["log"] = f"📢 拍卖会开启！共{len(s['active'])}件"
        elif s["phase"] == "active" and now >= s["end"]:
            s["phase"] = "idle"
            s["next"] = now + 10800
            log = "🔨 拍卖结束：\n"
            for it in s["active"]:
                if it["bidder"]:
                    b = self.gp(it["bidder"])
                    sl = self.gp(it["seller"])
                    sl.stones += it["bid"]
                    b.inv[it["item"]] = b.inv.get(it["item"], 0) + 1
                    log += f"【{it['item']}】{b.name}以{fmt_num(it['bid'])}拍得\n"
                else:
                    sl = self.gp(it["seller"])
                    sl.inv[it["item"]] = sl.inv.get(it["item"], 0) + 1
                    log += f"【{it['item']}】流拍退回\n"
            s["active"] = []
            s["log"] = log

    def consign(self, uid, item, mb_s):
        p = self.gp(uid)
        try:
            mb = int(mb_s)
        except:
            return "❌ 起拍价纯数字"
        if mb < 100000: return "❌ 最低10万"
        if p.inv.get(item, 0) <= 0: return "❌ 背包无此物"
        p.inv[item] -= 1
        self.auction["pending"].append({
            "seller": uid, "item": item,
            "min": mb, "bid": mb, "bidder": None
        })
        return f"📜 寄拍成功！【{item}】起拍{fmt_num(mb)}"

    def bid(self, uid, idx_s, price_s):
        p = self.gp(uid)
        try:
            idx = int(idx_s) - 1
            bp = int(price_s)
        except:
            return "❌ 编号和价格纯数字"
        if self.auction["phase"] != "active": return "❌ 拍卖未进行"
        if idx < 0 or idx >= len(self.auction["active"]): return "❌ 编号错误"
        it = self.auction["active"][idx]
        if bp <= it["bid"]: return f"❌ 须高于当前{fmt_num(it['bid'])}"
        if p.stones < bp: return "❌ 灵石不足"
        if it["seller"] == uid: return "❌ 不能拍自己的"
        if it["bidder"]:
            prev = self.gp(it["bidder"])
            prev.stones += it["bid"]
        p.stones -= bp
        it["bid"] = bp
        it["bidder"] = uid
        return f"🔨 出价成功！以{fmt_num(bp)}暂居【{it['item']}】最高"

    def show_auc(self, uid):
        self.check_auc()
        s = self.auction
        msg = s["log"] + "\n━━━\n"
        if s["phase"] == "active":
            msg += "🔥 拍卖进行中：\n"
            for i, it in enumerate(s["active"]):
                bn = self.players[it["bidder"]].name if it["bidder"] and it["bidder"] in self.players else "无人"
                msg += f"{i+1}.【{it['item']}】起{fmt_num(it['min'])}|当前{fmt_num(it['bid'])}({bn})\n"
            msg += "出价：出价 [编号] [价格]"
        else:
            msg += f"⏳ 下场：{time.strftime('%H:%M:%S', time.localtime(s['next']))}\n已寄拍{len(s['pending'])}件"
        return msg

    def handle_command(self, uid, msg):
        tid = self.tid(msg)
        reply = "未识别指令，发送【帮助】查看全部指令"
        try:
            self.check_auc()
            if msg in ["帮助", "新手引导", "指令", "菜单"]:
                reply = GUIDE_TEXT
            elif msg == "境界列表":
                reply = show_realm_list()
            elif msg.endswith("详情") and msg.replace("详情", "") in BRANCH_PATHS:
                reply = show_branch_detail(msg.replace("详情", ""))
            elif msg.startswith("功法列表"):
                t = msg.replace("功法列表", "").strip()
                reply = show_gongfa_list(t if t else None)
            elif msg.startswith("神通列表"):
                t = msg.replace("神通列表", "").strip()
                reply = show_shentong_list(t if t else None)
            elif msg.startswith("兵器列表"):
                t = msg.replace("兵器列表", "").strip()
                reply = show_weapon_list(t if t else None)
            elif msg.startswith("防具列表"):
                t = msg.replace("防具列表", "").strip()
                reply = show_armor_list(t if t else None)
            elif msg.startswith("丹药列表"):
                t = msg.replace("丹药列表", "").strip()
                reply = show_pill_list(t if t else None)
            elif msg == "符箓列表":
                reply = show_consumable_list()
            elif msg == "材料列表":
                reply = show_material_list()
            elif msg == "体质列表":
                reply = show_physique_list()
            elif msg == "我要修仙":
                reply = self.start(uid)
            elif msg == "我的状态":
                reply = self.status(uid)
            elif msg == "签到":
                reply = self.sign_in(uid)
            elif msg == "秘境":
                reply = self.explore(uid)
            elif msg == "帝关":
                reply = self.emperor(uid)
            elif msg == "闭关":
                reply = self.seclusion_start(uid)
            elif msg == "出关":
                reply = self.seclusion_end(uid)
            elif msg == "磨练":
                reply = self.do_temper(uid)
            elif msg == "突破":
                reply = self.breakthrough(uid)
            elif msg == "抗劫":
                reply = self.resist(uid)
            elif msg == "使用1点雷劫液":
                reply = self.use_liq(uid, 1)
            elif msg == "使用2点雷劫液":
                reply = self.use_liq(uid, 2)
            elif msg.startswith("选择道途"):
                reply = self.choose_path(uid, msg.replace("选择道途", "").strip())
            elif msg.startswith("种地"):
                try:
                    idx = int(msg.replace("种地", "").strip() or 0)
                    reply = self.plant(uid, idx)
                except:
                    reply = "❌ 格式：种地 0"
            elif msg.startswith("收获"):
                try:
                    idx = int(msg.replace("收获", "").strip() or 0)
                    reply = self.harvest(uid, idx)
                except:
                    reply = "❌ 格式：收获 0"
            elif msg.startswith("炼制"):
                reply = self.craft(uid, msg.replace("炼制", "").strip())
            elif msg.startswith("战功买"):
                reply = self.merit_buy(uid, msg.replace("战功买", "").strip())
            elif msg.startswith("挂店"):
                pts = msg.replace("挂店", "").strip().rsplit(" ", 1)
                reply = self.list_shop(uid, pts[0], pts[1]) if len(pts) == 2 else "❌ 格式：挂店 物品 价格"
            elif msg.startswith("买店"):
                reply = self.buy_shop(uid, msg.replace("买店", "").strip())
            elif msg == "拍卖行":
                reply = self.show_auc(uid)
            elif msg.startswith("寄拍"):
                pts = msg.replace("寄拍", "").strip().rsplit(" ", 1)
                reply = self.consign(uid, pts[0], pts[1]) if len(pts) == 2 else "❌ 格式：寄拍 物品 起拍价"
            elif msg.startswith("出价"):
                pts = msg.replace("出价", "").strip().split()
                reply = self.bid(uid, pts[0], pts[1]) if len(pts) == 2 else "❌ 格式：出价 编号 价格"
            elif msg.startswith("生成赠送码"):
                pts = msg.replace("生成赠送码", "").strip().split(" ", 1)
                reply = self.gen_gift(uid, pts[0], pts[1]) if len(pts) == 2 else "❌ 格式：生成赠送码 灵石/物品名 数量/名称"
            elif msg.startswith("领取赠送码"):
                reply = self.redeem_gift(uid, msg.replace("领取赠送码", "").strip())
            elif msg == "双修":
                reply = self.dual(uid)
            elif msg == "请教师父":
                reply = self.guidance(uid)
            elif msg.startswith("结为道侣"):
                reply = self.propose_dl(uid, tid) if tid else "❌ 请@对方"
            elif msg.startswith("接受道侣"):
                reply = self.accept_dl(uid, tid) if tid else "❌ 请@对方"
            elif msg.startswith("拜师"):
                reply = self.propose_ms(uid, tid) if tid else "❌ 请@对方"
            elif msg.startswith("收徒"):
                reply = self.accept_ap(uid, tid) if tid else "❌ 请@对方"
        except Exception as e:
            logger.error(f"异常:{e}\n{traceback.format_exc()}")
            reply = "⚠️ 指令处理异常，请稍后再试"
        return reply
