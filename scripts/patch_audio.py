# -*- coding: utf-8 -*-
import io

def read(p): return open(p, encoding='utf-8').read()
def write(p, s): open(p, 'w', encoding='utf-8', newline='').write(s)

base = r'D:\毕业设计\backend\src\main\java\com\luoyang\museum'

# 1) 实体
p = base + r'\entity\Relic.java'
s = read(p)
if 'audioUrl' not in s:
    s = s.replace(
        '    private String coverUrl;\n',
        '    private String coverUrl;\n\n'
        '    /** 语音讲解地址，如 /uploads/audio/1.mp3 */\n'
        '    private String audioUrl;\n', 1)
    write(p, s); print('Relic.java 已加 audioUrl')

# 2) 详情 VO
p = base + r'\vo\RelicDetailVO.java'
s = read(p)
if 'audioUrl' not in s:
    s = s.replace(
        '    private String coverUrl;\n',
        '    private String coverUrl;\n\n'
        '    @Schema(description = "语音讲解地址，可为空")\n'
        '    private String audioUrl;\n', 1)
    write(p, s); print('RelicDetailVO.java 已加 audioUrl')

# 3) Mapper XML：详情查询补字段 + 修复后台查询缺右括号
p = r'D:\毕业设计\backend\src\main\resources\mapper\RelicMapper.xml'
s = read(p)
if 'r.audio_url' not in s:
    s = s.replace(
        'r.summary, r.description, r.cover_url, r.view_count, r.status,',
        'r.summary, r.description, r.cover_url, r.audio_url, r.view_count, r.status,', 1)
    print('RelicMapper.xml 详情查询已加 audio_url')

bad = "                 OR r.relic_no LIKE CONCAT('%', #{keyword}, '%')\n        </if>"
good = "                 OR r.relic_no LIKE CONCAT('%', #{keyword}, '%'))\n        </if>"
if bad in s:
    s = s.replace(bad, good, 1)
    print('RelicMapper.xml 已修复后台搜索缺少右括号')
write(p, s)