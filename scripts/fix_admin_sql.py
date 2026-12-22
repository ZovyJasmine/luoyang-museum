# -*- coding: utf-8 -*-
p = r'D:\毕业设计\backend\src\main\resources\mapper\RelicMapper.xml'
s = open(p, encoding='utf-8').read()
old = """        <include refid="listJoins"/>
        WHERE r.deleted = 0
        <if test="keyword != null and keyword != ''">"""
new = """        <include refid="listJoins"/>
        LEFT JOIN relic_site st ON st.id = r.site_id
        WHERE r.deleted = 0
        <if test="keyword != null and keyword != ''">"""
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
open(p, 'w', encoding='utf-8', newline='').write(s)
print('后台查询已补 relic_site JOIN')