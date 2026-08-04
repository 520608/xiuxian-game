"""
AstrBot 插件启动文件
适配 AstrBot 框架
将此文件放入 AstrBot 的插件目录即可
"""
from astrbot.api.event import filter, AstrMessageEvent, MessageEventResult
from astrbot.api.star import Context, Star, register
from game import Game

@register("xianxiu", "修仙世界", "QQ修仙游戏机器人", "1.0.0")
class XianXiuPlugin(Star):
    def __init__(self, context: Context):
        super().__init__(context)
        self.g = Game()

    @filter.command("我要修仙")
    async def cmd_start(self, event: AstrMessageEvent):
        uid = str(event.get_sender_id())
        reply = self.g.handle_command(uid, "我要修仙")
        yield event.plain_result(reply)

    @filter.command("帮助")
    async def cmd_help(self, event: AstrMessageEvent):
        uid = str(event.get_sender_id())
        reply = self.g.handle_command(uid, "帮助")
        yield event.plain_result(reply)

    @filter.command("签到")
    async def cmd_sign(self, event: AstrMessageEvent):
        uid = str(event.get_sender_id())
        reply = self.g.handle_command(uid, "签到")
        yield event.plain_result(reply)

    @filter.command("我的状态")
    async def cmd_status(self, event: AstrMessageEvent):
        uid = str(event.get_sender_id())
        reply = self.g.handle_command(uid, "我的状态")
        yield event.plain_result(reply)

    @filter.command("秘境")
    async def cmd_explore(self, event: AstrMessageEvent):
        uid = str(event.get_sender_id())
        reply = self.g.handle_command(uid, "秘境")
        yield event.plain_result(reply)

    @filter.command("帝关")
    async def cmd_emperor(self, event: AstrMessageEvent):
        uid = str(event.get_sender_id())
        reply = self.g.handle_command(uid, "帝关")
        yield event.plain_result(reply)

    @filter.command("闭关")
    async def cmd_sec_start(self, event: AstrMessageEvent):
        uid = str(event.get_sender_id())
        reply = self.g.handle_command(uid, "闭关")
        yield event.plain_result(reply)

    @filter.command("出关")
    async def cmd_sec_end(self, event: AstrMessageEvent):
        uid = str(event.get_sender_id())
        reply = self.g.handle_command(uid, "出关")
        yield event.plain_result(reply)

    @filter.command("磨练")
    async def cmd_temper(self, event: AstrMessageEvent):
        uid = str(event.get_sender_id())
        reply = self.g.handle_command(uid, "磨练")
        yield event.plain_result(reply)

    @filter.command("突破")
    async def cmd_break(self, event: AstrMessageEvent):
        uid = str(event.get_sender_id())
        reply = self.g.handle_command(uid, "突破")
        yield event.plain_result(reply)

    @filter.command("抗劫")
    async def cmd_resist(self, event: AstrMessageEvent):
        uid = str(event.get_sender_id())
        reply = self.g.handle_command(uid, "抗劫")
        yield event.plain_result(reply)

    @filter.command("双修")
    async def cmd_dual(self, event: AstrMessageEvent):
        uid = str(event.get_sender_id())
        reply = self.g.handle_command(uid, "双修")
        yield event.plain_result(reply)

    @filter.command("请教师父")
    async def cmd_guidance(self, event: AstrMessageEvent):
        uid = str(event.get_sender_id())
        reply = self.g.handle_command(uid, "请教师父")
        yield event.plain_result(reply)

    @filter.command("拍卖行")
    async def cmd_auction(self, event: AstrMessageEvent):
        uid = str(event.get_sender_id())
        reply = self.g.handle_command(uid, "拍卖行")
        yield event.plain_result(reply)

    @filter.command("境界列表")
    async def cmd_realm_list(self, event: AstrMessageEvent):
        uid = str(event.get_sender_id())
        reply = self.g.handle_command(uid, "境界列表")
        yield event.plain_result(reply)

    @filter.command("体质列表")
    async def cmd_physique_list(self, event: AstrMessageEvent):
        uid = str(event.get_sender_id())
        reply = self.g.handle_command(uid, "体质列表")
        yield event.plain_result(reply)

    @filter.command("符箓列表")
    async def cmd_consumable_list(self, event: AstrMessageEvent):
        uid = str(event.get_sender_id())
        reply = self.g.handle_command(uid, "符箓列表")
        yield event.plain_result(reply)

    @filter.command("材料列表")
    async def cmd_material_list(self, event: AstrMessageEvent):
        uid = str(event.get_sender_id())
        reply = self.g.handle_command(uid, "材料列表")
        yield event.plain_result(reply)

    @filter.command("使用1点雷劫液")
    async def cmd_liq1(self, event: AstrMessageEvent):
        uid = str(event.get_sender_id())
        reply = self.g.handle_command(uid, "使用1点雷劫液")
        yield event.plain_result(reply)

    @filter.command("使用2点雷劫液")
    async def cmd_liq2(self, event: AstrMessageEvent):
        uid = str(event.get_sender_id())
        reply = self.g.handle_command(uid, "使用2点雷劫液")
        yield event.plain_result(reply)

    @filter.regex(r"^(选择道途|种地|收获|炼制|战功买|挂店|买店|寄拍|出价|生成赠送码|领取赠送码|功法列表|神通列表|兵器列表|防具列表|丹药列表|结为道侣|接受道侣|拜师|收徒|新手引导|指令|菜单|.+详情)")
    async def cmd_regex(self, event: AstrMessageEvent):
        uid = str(event.get_sender_id())
        msg = event.message_str.strip()
        reply = self.g.handle_command(uid, msg)
        yield event.plain_result(reply)
