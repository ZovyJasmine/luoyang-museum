package com.luoyang.museum.service;

import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.vo.AdminUserVO;

import java.util.List;
import java.util.Map;

public interface AdminUserService {

    /** 列表：支持关键词、角色、状态三种筛选 */
    PageResult<AdminUserVO> page(int page, int size, String keyword, String role, Integer status);

    /** 顶部统计卡片 */
    Map<String, Object> stats();

    /** 单个用户详情（含收藏数、行为数、会话数） */
    Map<String, Object> detail(Long id);

    /** 禁用/启用；禁用同时让该用户已登录的令牌失效 */
    void updateStatus(Long id, Integer status);

    /** 修改角色；降级时旧登录态一并失效 */
    void updateRole(Long id, String role);

    /** 修改昵称、邮箱、备注 */
    void updateProfile(Long id, String nickname, String email, String remark);

    /** 批量启用/禁用，返回实际处理条数 */
    int batchStatus(List<Long> ids, Integer status);

    /** 重置为随机 8 位密码，返回明文（由管理员告知用户） */
    String resetPassword(Long id);

    /** 删除用户及其收藏、验证码、登录失败记录 */
    void delete(Long id);

    /** 导出当前筛选结果为 CSV 文本 */
    String exportCsv(String keyword, String role, Integer status);
}
