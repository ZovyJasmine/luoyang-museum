package com.luoyang.museum.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.luoyang.museum.entity.SysUser;
import com.luoyang.museum.vo.AdminUserVO;
import org.apache.ibatis.annotations.Param;

import java.util.Map;

public interface SysUserMapper extends BaseMapper<SysUser> {

    /**
     * 后台用户列表：带收藏数、行为数，支持关键词/角色/状态筛选。
     * 筛选条件为 null 时表示不限制。
     */
    IPage<AdminUserVO> selectAdminUserPage(Page<AdminUserVO> page,
                                           @Param("keyword") String keyword,
                                           @Param("role") String role,
                                           @Param("status") Integer status);

    /** 用户管理页顶部的统计数字 */
    Map<String, Object> selectStats();
}
