p = r"D:\毕业设计\frontend\src\api\index.js"
s = open(p, encoding="utf-8").read()
if "adminUsers" not in s:
    s += chr(10) + """/* ---------- 后台用户管理 ---------- */
export const adminUsers = (params) => http.get('/admin/users', { params })
export const adminUserStatus = (id, status) =>
  http.patch(`/admin/users/${id}/status`, null, { params: { status } })
export const adminResetUserPassword = (id) => http.post(`/admin/users/${id}/reset-password`)
export const adminDeleteUser = (id) => http.delete(`/admin/users/${id}`)
"""
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("api 已加用户管理接口")