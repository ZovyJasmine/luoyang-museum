# -*- coding: utf-8 -*-
p = r'D:\毕业设计\backend\src\main\resources\mapper\RelicMapper.xml'
s = open(p, encoding='utf-8').read()

# 1) 列表公共字段加 site_id
s = s.replace(
    "        r.id, r.name, r.relic_no, r.summary, r.cover_url, r.view_count,\n        r.level,",
    "        r.id, r.name, r.relic_no, r.summary, r.cover_url, r.view_count,\n        r.level, r.site_id,")

# 2) 详情加出土地字段与 JOIN
s = s.replace(
    "               r.level, r.hall,\n               CASE r.level",
    "               r.level, r.hall,\n               r.site_id, st.name AS site_name, st.lng AS site_lng, st.lat AS site_lat,\n               CASE r.level")
s = s.replace(
    "        <include refid=\"listJoins\"/>\n        WHERE r.id = #{id} AND r.deleted = 0",
    "        <include refid=\"listJoins\"/>\n        LEFT JOIN relic_site st ON st.id = r.site_id\n        WHERE r.id = #{id} AND r.deleted = 0")

# 3) 新增地图查询
anchor = "    <!-- 后台列表：不限制 status，草稿也能看到 -->"
if 'selectMapItems' not in s:
    s = s.replace(anchor, '''    <!-- 地图用：所有上架文物的卡片字段 + 出土地 ID，前端按 site_id 聚合 -->
    <select id="selectMapItems" resultType="com.luoyang.museum.vo.RelicListVO">
        SELECT <include refid="listColumns"/>
        <include refid="listJoins"/>
        WHERE r.deleted = 0 AND r.status = 1
        ORDER BY r.sort_no ASC, r.id ASC
    </select>

''' + anchor)

open(p, 'w', encoding='utf-8', newline='').write(s)
print('RelicMapper.xml 已更新')
print('含 site_id:', 'r.site_id' in s)
print('含 selectMapItems:', 'selectMapItems' in s)
print('含 relic_site JOIN:', 'JOIN relic_site st' in s)