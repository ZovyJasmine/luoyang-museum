package com.luoyang.museum.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.luoyang.museum.common.BizException;
import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.dto.AdminAccountSaveDTO;
import com.luoyang.museum.entity.SysAdmin;
import com.luoyang.museum.mapper.SysAdminMapper;
import com.luoyang.museum.service.AdminAccountService;
import com.luoyang.museum.util.CurrentAdmin;
import com.luoyang.museum.vo.AdminAccountVO;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

import java.security.SecureRandom;
import java.util.Set;

@Service
@RequiredArgsConstructor
public class AdminAccountServiceImpl implements AdminAccountService {

    private static final String CHARS = "abcdefghjkmnpqrstuvwxyz23456789";
    private static final Set<String> ROLES = Set.of("SUPER", "EDITOR");

    private final SysAdminMapper adminMapper;
    private final PasswordEncoder passwordEncoder;
    private final CurrentAdmin currentAdmin;

    @Override
    public PageResult<AdminAccountVO> page(int page, int size, String keyword) {
        Page<SysAdmin> mpPage = new Page<>(Math.max(1, page), Math.min(50, Math.max(1, size)));
        var q = Wrappers.<SysAdmin>lambdaQuery();
        if (keyword != null && !keyword.isBlank()) {
            String kw = keyword.trim();
            q.and(w -> w.like(SysAdmin::getUsername, kw).or().like(SysAdmin::getNickname, kw));
        }
        q.orderByAsc(SysAdmin::getId);
        Page<SysAdmin> result = adminMapper.selectPage(mpPage, q);
        Page<AdminAccountVO> voPage = new Page<>(result.getCurrent(), result.getSize(), result.getTotal());
        voPage.setRecords(result.getRecords().stream().map(this::toVO).toList());
        return PageResult.of(voPage);
    }

    @Override
    public Long create(AdminAccountSaveDTO dto) {
        String username = dto.getUsername() == null ? "" : dto.getUsername().trim();
        if (adminMapper.selectCount(Wrappers.<SysAdmin>lambdaQuery()
                .eq(SysAdmin::getUsername, username)) > 0) {
            throw new BizException(400, "该登录账号已存在");
        }
        if (dto.getPassword() == null || dto.getPassword().length() < 6) {
            throw new BizException(400, "新增账号必须设置至少 6 位密码");
        }
        SysAdmin admin = new SysAdmin();
        admin.setUsername(username);
        admin.setPassword(passwordEncoder.encode(dto.getPassword()));
        admin.setNickname(dto.getNickname() == null || dto.getNickname().isBlank() ? username : dto.getNickname().trim());
        admin.setRole(normalizeRole(dto.getRole()));
        admin.setStatus(dto.getStatus() == null ? 1 : dto.getStatus());
        admin.setLoginCount(0);
        adminMapper.insert(admin);
        return admin.getId();
    }

    @Override
    public void update(Long id, AdminAccountSaveDTO dto) {
        SysAdmin admin = require(id);
        String role = normalizeRole(dto.getRole());
        Integer status = dto.getStatus() == null ? admin.getStatus() : dto.getStatus();
        if (status != 0 && status != 1) {
            throw new BizException(400, "状态值不合法");
        }
        if (currentAdmin.isSelf(id) && status == 0) {
            throw new BizException(400, "不能禁用自己的账号");
        }
        if ("SUPER".equals(admin.getRole()) && !"SUPER".equals(role)) {
            assertNotLastSuper("至少要保留一个超级管理员");
        }
        if ("SUPER".equals(admin.getRole()) && status == 0) {
            assertNotLastSuper("至少要保留一个可用的超级管理员");
        }

        SysAdmin update = new SysAdmin();
        update.setId(id);
        update.setNickname(dto.getNickname() == null ? null : dto.getNickname().trim());
        update.setRole(role);
        update.setStatus(status);
        if (dto.getPassword() != null && !dto.getPassword().isBlank()) {
            if (dto.getPassword().length() < 6) {
                throw new BizException(400, "密码至少 6 位");
            }
            update.setPassword(passwordEncoder.encode(dto.getPassword()));
        }
        adminMapper.updateById(update);
    }

    @Override
    public String resetPassword(Long id) {
        require(id);
        String pwd = randomPassword(10);
        SysAdmin update = new SysAdmin();
        update.setId(id);
        update.setPassword(passwordEncoder.encode(pwd));
        adminMapper.updateById(update);
        return pwd;
    }

    @Override
    public void delete(Long id) {
        SysAdmin admin = require(id);
        if (currentAdmin.isSelf(id)) {
            throw new BizException(400, "不能删除自己的账号");
        }
        if ("SUPER".equals(admin.getRole())) {
            assertNotLastSuper("至少要保留一个超级管理员");
        }
        adminMapper.deleteById(id);
    }

    /* ---------------- 内部工具 ---------------- */

    private SysAdmin require(Long id) {
        SysAdmin admin = adminMapper.selectById(id);
        if (admin == null) {
            throw new BizException(404, "账号不存在");
        }
        return admin;
    }

    private void assertNotLastSuper(String message) {
        Long count = adminMapper.selectCount(Wrappers.<SysAdmin>lambdaQuery()
                .eq(SysAdmin::getRole, "SUPER").eq(SysAdmin::getStatus, 1));
        if (count != null && count <= 1) {
            throw new BizException(400, message);
        }
    }

    private String normalizeRole(String role) {
        String r = role == null || role.isBlank() ? "EDITOR" : role.trim().toUpperCase();
        if (!ROLES.contains(r)) {
            throw new BizException(400, "角色只能是 SUPER / EDITOR");
        }
        return r;
    }

    private AdminAccountVO toVO(SysAdmin a) {
        AdminAccountVO vo = new AdminAccountVO();
        vo.setId(a.getId());
        vo.setUsername(a.getUsername());
        vo.setNickname(a.getNickname());
        vo.setRole(a.getRole());
        vo.setStatus(a.getStatus());
        vo.setLoginCount(a.getLoginCount());
        vo.setLastLoginTime(a.getLastLoginTime());
        vo.setCreateTime(a.getCreateTime());
        return vo;
    }

    private String randomPassword(int len) {
        SecureRandom random = new SecureRandom();
        StringBuilder sb = new StringBuilder();
        for (int i = 0; i < len; i++) {
            sb.append(CHARS.charAt(random.nextInt(CHARS.length())));
        }
        return sb.toString();
    }
}
