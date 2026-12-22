R = r"D:\毕业设计\frontend\src"
NL = chr(10)

# 路由
p = R + r"\router\index.js"
s = open(p, encoding="utf-8").read()
if "admin-users" not in s:
    s = s.replace("      { path: 'categories', name: 'admin-categories', component: () => import('@/views/admin/AdminCategory.vue') }",
                  "      { path: 'categories', name: 'admin-categories', component: () => import('@/views/admin/AdminCategory.vue') }," + NL +
                  "      { path: 'users', name: 'admin-users', component: () => import('@/views/admin/AdminUserList.vue') }", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("路由已加 users")

# 菜单
p = R + r"\views\admin\AdminLayout.vue"
s = open(p, encoding="utf-8").read()
if "/admin/users" not in s:
    s = s.replace('        <router-link to="/admin/categories" class="item"><el-icon><Files /></el-icon> 分类管理</router-link>',
                  '        <router-link to="/admin/categories" class="item"><el-icon><Files /></el-icon> 分类管理</router-link>' + NL +
                  '        <router-link to="/admin/users" class="item"><el-icon><UserFilled /></el-icon> 用户管理</router-link>', 1)
    s = s.replace("  if (route.path.includes('dashboard')) return '数据看板'",
                  "  if (route.path.includes('dashboard')) return '数据看板'" + NL +
                  "  if (route.path.includes('users')) return '用户管理'", 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("菜单已加用户管理")