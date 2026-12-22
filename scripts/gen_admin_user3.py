p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\service\AdminUserService.java"
open(p, "w", encoding="utf-8", newline="").write("""package com.luoyang.museum.service;

import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.vo.AdminUserVO;

public interface AdminUserService {

    PageResult<AdminUserVO> page(int page, int size, String keyword);

    /** 禁用/启用；禁用同时让该用户已登录的令牌失效 */
    void updateStatus(Long id, Integer status);

    /** 重置为随机 8 位密码，返回明文（由管理员告知用户） */
    String resetPassword(Long id);

    /** 删除用户及其收藏、验证码、登录失败记录 */
    void delete(Long id);
}
""")
print("AdminUserService 已生成")