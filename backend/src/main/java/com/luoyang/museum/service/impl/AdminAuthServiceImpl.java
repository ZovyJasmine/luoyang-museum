package com.luoyang.museum.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.luoyang.museum.common.BizException;
import com.luoyang.museum.dto.AdminLoginDTO;
import com.luoyang.museum.entity.SysAdmin;
import com.luoyang.museum.entity.SysUser;
import com.luoyang.museum.mapper.SysAdminMapper;
import com.luoyang.museum.mapper.SysUserMapper;
import com.luoyang.museum.service.AdminAuthService;
import com.luoyang.museum.service.AuditService;
import com.luoyang.museum.util.JwtUtil;
import com.luoyang.museum.vo.AdminLoginVO;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;

/**
 * 后台登录。
 *
 * 两种账号都允许登录后台：
 * 1. sys_admin 表（独立的后台账号，角色默认 SUPER）；
 * 2. sys_user 表里 role 为 EDITOR / ADMIN 的前台账号，
 *    这样"把某个用户设成内容管理员"之后，他就能用自己的前台账号进后台。
 */
@Service
@RequiredArgsConstructor
public class AdminAuthServiceImpl implements AdminAuthService {

    private final SysAdminMapper adminMapper;
    private final SysUserMapper userMapper;
    private final PasswordEncoder passwordEncoder;
    private final JwtUtil jwtUtil;
    private final AuditService auditService;

    @Override
    public AdminLoginVO login(AdminLoginDTO dto) {
        String username = dto.getUsername().trim();

        SysAdmin admin = adminMapper.selectOne(Wrappers.<SysAdmin>lambdaQuery()
                .eq(SysAdmin::getUsername, username));

        // 后台账号表里存在同名账号时，只认后台账号的密码，不再去用户表兜底，
        // 避免两套体系同名时互相串号
        if (admin != null) {
            // 用户名不存在和密码错误返回同一句提示，避免别人通过报错试探出哪些账号存在
            if (!passwordEncoder.matches(dto.getPassword(), admin.getPassword())) {
                throw new BizException(401, "用户名或密码错误");
            }
            if (admin.getStatus() == null || admin.getStatus() != 1) {
                throw new BizException(403, "该账号已被禁用");
            }
            String role = (admin.getRole() == null || admin.getRole().isBlank()) ? "SUPER" : admin.getRole();
            AdminLoginVO vo = new AdminLoginVO();
            vo.setToken(jwtUtil.generateAdmin(admin.getId(), admin.getUsername(), role, "admin"));
            vo.setUsername(admin.getUsername());
            vo.setNickname(admin.getNickname() == null ? admin.getUsername() : admin.getNickname());
            vo.setRole(role);
            vo.setSource("admin");
            touchLogin(admin);
            auditService.logAs(admin.getId(), admin.getUsername(), role, "admin",
                    "登录", "登录后台", "管理员 " + admin.getUsername(), null);
            return vo;
        }

        // 前台用户升级为管理员的情况
        SysUser user = userMapper.selectOne(Wrappers.<SysUser>lambdaQuery()
                .eq(SysUser::getUsername, username));
        if (user == null || !passwordEncoder.matches(dto.getPassword(), user.getPassword())) {
            throw new BizException(401, "用户名或密码错误");
        }
        if (user.getStatus() == null || user.getStatus() != 1) {
            throw new BizException(403, "该账号已被禁用");
        }
        if (!"EDITOR".equals(user.getRole()) && !"ADMIN".equals(user.getRole())) {
            throw new BizException(403, "该账号没有后台管理权限");
        }

        AdminLoginVO vo = new AdminLoginVO();
        vo.setToken(jwtUtil.generateAdmin(user.getId(), user.getUsername(), user.getRole(), "user"));
        vo.setUsername(user.getUsername());
        vo.setNickname(user.getNickname() == null ? user.getUsername() : user.getNickname());
        vo.setRole(user.getRole());
        vo.setSource("user");
        auditService.logAs(user.getId(), user.getUsername(), user.getRole(), "user",
                "登录", "登录后台", "前台账号 " + user.getUsername() + "（角色 " + user.getRole() + "）", null);
        return vo;
    }

    /** 记录后台账号的最近登录时间与累计次数（失败不影响登录） */
    private void touchLogin(SysAdmin admin) {
        try {
            SysAdmin update = new SysAdmin();
            update.setId(admin.getId());
            update.setLastLoginTime(LocalDateTime.now());
            update.setLoginCount((admin.getLoginCount() == null ? 0 : admin.getLoginCount()) + 1);
            adminMapper.updateById(update);
        } catch (Exception ignore) {
            // 统计失败忽略
        }
    }
}
