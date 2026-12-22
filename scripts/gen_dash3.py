R = r"D:\毕业设计\frontend\src"

# 1) 路由
p = R + r"\router\index.js"
s = open(p, encoding="utf-8").read()
if "admin-dashboard" not in s:
    s = s.replace('{ path: \'\', redirect: \'/admin/relics\' },',
                  '{ path: \'\', redirect: \'/admin/dashboard\' },' + chr(10) +
                  '      { path: \'dashboard\', name: \'admin-dashboard\', component: () => import(\'@/views/admin/AdminDashboard.vue\') },', 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("路由已加 dashboard")

# 2) 侧边栏菜单
p = R + r"\views\admin\AdminLayout.vue"
s = open(p, encoding="utf-8").read()
if "/admin/dashboard" not in s:
    s = s.replace('        <router-link to="/admin/relics" class="item"><el-icon><Collection /></el-icon> 文物管理</router-link>',
                  '        <router-link to="/admin/dashboard" class="item"><el-icon><DataLine /></el-icon> 数据看板</router-link>' + chr(10) +
                  '        <router-link to="/admin/relics" class="item"><el-icon><Collection /></el-icon> 文物管理</router-link>', 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("侧边栏已加数据看板")

# 3) 顶栏标题
p = R + r"\views\admin\AdminLayout.vue"
s = open(p, encoding="utf-8").read()
if "数据看板'" not in s:
    s = s.replace("  if (route.path.includes('categories')) return '分类管理'",
                  "  if (route.path.includes('dashboard')) return '数据看板'" + chr(10) +
                  "  if (route.path.includes('categories')) return '分类管理'", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("顶栏标题已加")