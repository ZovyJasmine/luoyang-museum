p = r"D:\毕业设计\frontend\src\api\index.js"
s = open(p, encoding="utf-8").read()
if "sendResetCode" not in s:
    s = s + chr(10) + "export const sendResetCode = (username) => http.post('/user/forgot/send-code', { username })" + chr(10)
    s = s + "export const resetPassword = (data) => http.post('/user/forgot/reset', data)" + chr(10)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("api 已加重置接口")
else:
    print("已存在")