# -*- coding: utf-8 -*-
import asyncio, os, edge_tts
text = ('三轮铜鸠车，西晋。鸠车整体铸成昂首的鸠鸟形，鸟身圆浑，双翼外侧各有一轮，尾下另设小轮支撑，'
        '形成稳定的三点着地结构；胸前有环，可穿绳牵引。鸠车是汉代以来常见的儿童玩具，'
        '“鸠”与“久”谐音，寓长寿之意。此件1955年出土于偃师城关下田寨砖厂，长10厘米、高6.5厘米。')
out = r'D:\毕业设计\build\tts_test.mp3'
async def main():
    c = edge_tts.Communicate(text, 'zh-CN-XiaoxiaoNeural', rate='-5%')
    await c.save(out)
asyncio.run(main())
print('生成:', out, os.path.getsize(out)//1024, 'KB')