"""
QQ频道机器人启动文件
使用 qq-botpy 框架
安装：pip install qq-botpy
"""
import botpy
from botpy.message import Message
from game import Game

class XianXiuBot(botpy.Client):
    def __init__(self, *a, **kw):
        super().__init__(*a, **kw)
        self.g = Game()

    async def on_at_message_create(self, message: Message):
        msg = message.content.strip()
        uid = message.author.id
        reply = self.g.handle_command(uid, msg)
        await message.reply(content=reply)

if __name__ == "__main__":
    intents = botpy.Intents(public_guild_messages=True, public_messages=True)
    client = XianXiuBot(intents=intents)
    client.run(appid="你的appid", token="你的token") 
    python bot_qq.py

