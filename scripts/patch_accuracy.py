# -*- coding: utf-8 -*-
B = r'D:\毕业设计\backend\src\main\java\com\luoyang\museum'

p = B + r'\entity\RelicSite.java'
s = open(p, encoding='utf-8').read()
s = s.replace('''    /** 位置精度 */
    private String precision;''', '''    /** 位置精度（数据库列名用 accuracy，避开 MySQL 保留字 precision） */
    private String accuracy;''')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('RelicSite 字段已改为 accuracy')

p = B + r'\service\impl\SiteServiceImpl.java'
s = open(p, encoding='utf-8').read()
s = s.replace('vo.setPrecision(site.getPrecision());', 'vo.setPrecision(site.getAccuracy());')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('SiteServiceImpl 映射已更新')