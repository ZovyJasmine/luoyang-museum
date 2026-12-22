p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\service\impl\AdminUserServiceImpl.java"
code = """package com.luoyang.museum.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.luoyang.museum.common.BizException;
import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.entity.EmailCode;
import com.luoyang.museum.entity.LoginAttempt;
import com.luoyang.museum.entity.SysUser;
import com.luoyang.museum.entity.UserFavorite;
import com.luoyang.museum.mapper.EmailCodeMapper;
import com.luoyang.museum.mapper.LoginAttemptMapper;
import com.luoyang.museum.mapper.SysUserMapper;
import com.luoyang.museum.mapper.UserFavoriteMapper;
import com.luoyang.museum.service.AdminUserService;
import com.luoyang.museum.vo.AdminUserVO;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.security.SecureRandom;

@Service
@RequiredArgsConstructor
public class AdminUserServiceImpl implements AdminUserService {

    private static final String CHARS = "abcdefghjkmnpqrstuvwxyz23456789";

    private final SysUserMapper userMapper;
    private final UserFavoriteMapper favoriteMapper;
    private final EmailCodeMapper emailCodeMapper;
    private final LoginAttemptMapper loginAttemptMapper;
    private final PasswordEncoder passwordEncoder;

    @Override
    public PageResult<AdminUserVO> page(int page, int size, String keyword) {
        Page<AdminUserVO> mpPage = new Page<>(Math.max(1, page), Math.min(50, Math.max(1, size)));
        return PageResult.of(userMapper.selectAdminUserPage(mpPage,
                keyword == null ? null : keyword.trim()));
    }

    @Override
    public void updateStatus(Long id, Integer status) {
        SysUser user = userMapper.selectById(id);
        if (user == null) {
            throw new BizException(404, "用户不存在");
        }
        SysUser update = new SysUser();
        update.setId(id);
        update.setStatus(status);
        // 禁用时把令牌版本 +1，让该用户已登录的会话立即失效
        if (status != null && status == 0) {
            update.setTokenVersion((user.getTokenVersion() == null ? 0 : user.getTokenVersion()) + 1);
        }
        userMapper.updateById(update);
    }

    @Override
    public String resetPassword(Long id) {
        SysUser user = userMapper.selectById(id);
        if (user == null) {
            throw new BizException(404, "用户不存在");
        }
        String pwd = randomPassword(8);
        SysUser update = new SysUser();
        update.setId(id);
        update.setPassword(passwordEncoder.encode(pwd));
        update.setTokenVersion((user.getTokenVersion() == null ? 0 : user.getTokenVersion()) + 1);
        userMapper.updateById(update);
        return pwd;
    }

    @Override
    @Transactional
    public void delete(Long id) {
        SysUser user = userMapper.selectById(id);
        if (user == null) {
            throw new BizException(404, "用户不存在");
        }
        favoriteMapper.delete(Wrappers.<UserFavorite>lambdaQuery().eq(UserFavorite::getUserId, id));
        emailCodeMapper.delete(Wrappers.<EmailCode>lambdaQuery().eq(EmailCode::getUsername, user.getUsername()));
        loginAttemptMapper.delete(Wrappers.<LoginAttempt>lambdaQuery()
                .eq(LoginAttempt::getAttemptType, "username")
                .eq(LoginAttempt::getIdentifier, user.getUsername()));
        userMapper.deleteById(id);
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
"""
open(p, "w", encoding="utf-8", newline="").write(code)
print("AdminUserServiceImpl 已生成")