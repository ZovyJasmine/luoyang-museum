p = r"D:\毕业设计\frontend\src\views\TimelineView.vue"
s = open(p, encoding="utf-8").read()
NL = chr(10)

if "mode-switch" not in s:
    old = '    <div v-loading="loading" class="track-wrap card">'
    new = ('    <div class="mode-switch">' + NL +
           '      <el-radio-group v-model="mode">' + NL +
           '        <el-radio-button value="dynasty">按朝代</el-radio-button>' + NL +
           '        <el-radio-button value="year">按出土年份</el-radio-button>' + NL +
           '        <el-radio-button value="category">按文物分类</el-radio-button>' + NL +
           '      </el-radio-group>' + NL +
           '    </div>' + NL + NL +
           old)
    assert old in s
    s = s.replace(old, new, 1)
    # 标题：年份模式补"年"
    s = s.replace('<h2 class="section-title">{{ current?.name || \'全部\' }}</h2>',
                  '<h2 class="section-title">{{ current?.name || \'全部\' }}{{ mode === \'year\' && current && current.name !== \'其他\' ? \' 年\' : \'\' }}</h2>', 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("模板已加切换器")