# -*- coding: utf-8 -*-
import re, json
h = open(r'D:\毕业设计\build\mapdemo\index.html', encoding='utf-8').read()
m = re.search(r'const SITES = (\[.*?\]);\n', h, re.S)
data = m.group(1)
print('DATA 长度', len(data))
print('反引号:', '`' in data, '| 美元花括号:', '$' + '{' in data, '| 脚本结束标签:', '</script>' in data)
json.loads(data)
print('JSON 解析 OK，地点数', len(json.loads(data)))