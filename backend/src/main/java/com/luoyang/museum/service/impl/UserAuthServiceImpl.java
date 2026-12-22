package com.luoyang.museum.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.luoyang.museum.common.BizException;
import com.luoyang.museum.dto.UserLoginDTO;
import com.luoyang.museum.dto.UserRegisterDTO;
import com.luoyang.museum.entity.EmailCode;
import com.luoyang.museum.entity.SysUser;
import com.luoyang.museum.entity.UserFavorite;
import com.luoyang.museum.mapper.EmailCodeMapper;
import com.luoyang.museum.mapper.SysUserMapper;
import com.luoyang.museum.mapper.UserFavoriteMapper;
import com.luoyang.museum.service.LoginAttemptService;
import com.luoyang.museum.service.MailService;
import com.luoyang.museum.service.UserAuthService;
import com.luoyang.museum.util.JwtUtil;
import com.luoyang.museum.vo.UserLoginVO;
import com.luoyang.museum.vo.UserVO;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

import java.time.Duration;
import java.time.LocalDateTime;
import java.util.concurrent.ThreadLocalRandom;

@Service
@RequiredArgsConstructor
public class UserAuthServiceImpl implements UserAuthService {

    private static final int CODE_MINUTES = 10;
    private static final int SEND_INTERVAL_SECONDS = 60;

    private final SysUserMapper userMapper;
    private final UserFavoriteMapper favoriteMapper;
    private final PasswordEncoder passwordEncoder;
    private final JwtUtil jwtUtil;
    private final LoginAttemptService loginAttemptService;
    private final EmailCodeMapper emailCodeMapper;
    private final MailService mailService;

    @Override
    public UserLoginVO register(UserRegisterDTO dto) {
        String username = dto.getUsername().trim();
        Long exists = userMapper.selectCount(Wrappers.<SysUser>lambdaQuery()
                .eq(SysUser::getUsername, username));
        if (exists != null && exists > 0) {
            throw new BizException(409, "该用户名已被注册");
        }

        SysUser user = new SysUser();
        user.setUsername(username);
        user.setPassword(passwordEncoder.encode(dto.getPassword()));
        user.setNickname((dto.getNickname() == null || dto.getNickname().isBlank())
                ? username : dto.getNickname().trim());
        String email = dto.getEmail() == null ? "" : dto.getEmail().trim();
        user.setEmail(email.isEmpty() ? null : email);
        user.setStatus(1);
        user.setTokenVersion(0);
        userMapper.insert(user);

        return buildLoginVO(user);
    }

    @Override
    public UserLoginVO login(UserLoginDTO dto) {
        String username = dto.getUsername().trim();

        // 已锁定直接拒绝，避免继续尝试
        loginAttemptService.checkNotLocked(username);

        SysUser user = userMapper.selectOne(Wrappers.<SysUser>lambdaQuery()
                .eq(SysUser::getUsername, username));
        if (user == null || !passwordEncoder.matches(dto.getPassword(), user.getPassword())) {
            int remaining = loginAttemptService.onFailure(username);
            if (remaining <= 0) {
                throw new BizException(429, "密码错误次数过多，请 60 秒后再试");
            }
            // 统一提示，不暴露账号是否存在
            throw new BizException(401, "用户名或密码错误，还可尝试 " + remaining + " 次");
        }
        if (user.getStatus() == null || user.getStatus() != 1) {
            throw new BizException(403, "该账号已被禁用");
        }

        loginAttemptService.onSuccess(username);
        recordLogin(user);
        return buildLoginVO(user);
    }

    /** 记录最近登录时间与累计登录次数；统计失败不能影响正常登录 */
    private void recordLogin(SysUser user) {
        try {
            SysUser update = new SysUser();
            update.setId(user.getId());
            update.setLastLoginTime(LocalDateTime.now());
            update.setLoginCount((user.getLoginCount() == null ? 0 : user.getLoginCount()) + 1);
            userMapper.updateById(update);
        } catch (Exception ignore) {
            // 登录统计属于附加信息，出错时直接跳过
        }
    }

    @Override
    public UserVO profile(Long userId) {
        SysUser user = userMapper.selectById(userId);
        if (user == null) {
            throw new BizException(404, "用户不存在");
        }
        UserVO vo = new UserVO();
        vo.setId(user.getId());
        vo.setUsername(user.getUsername());
        vo.setNickname(user.getNickname());
        Long count = favoriteMapper.selectCount(Wrappers.<UserFavorite>lambdaQuery()
                .eq(UserFavorite::getUserId, userId));
        vo.setFavoriteCount(count == null ? 0L : count);
        return vo;
    }


    @Override
    public String sendResetCode(String username) {
        SysUser user = userMapper.selectOne(Wrappers.<SysUser>lambdaQuery()
                .eq(SysUser::getUsername, username));
        if (user == null) {
            throw new BizException(404, "该用户名不存在");
        }
        if (user.getEmail() == null || user.getEmail().isBlank()) {
            throw new BizException(400, "该账号未绑定邮箱，请联系管理员重置密码");
        }

        // 同一账号 60 秒内只允许发一次，避免被当成邮件轰炸工具
        EmailCode last = emailCodeMapper.selectOne(Wrappers.<EmailCode>lambdaQuery()
                .eq(EmailCode::getUsername, username)
                .eq(EmailCode::getScene, "reset")
                .orderByDesc(EmailCode::getId)
                .last("LIMIT 1"));
        if (last != null && last.getCreateTime() != null
                && Duration.between(last.getCreateTime(), LocalDateTime.now()).getSeconds() < SEND_INTERVAL_SECONDS) {
            throw new BizException(429, "验证码发送过于频繁，请稍后再试");
        }

        String code = String.format("%06d", ThreadLocalRandom.current().nextInt(1000000));
        EmailCode record = new EmailCode();
        record.setUsername(username);
        record.setEmail(user.getEmail());
        record.setCode(code);
        record.setScene("reset");
        record.setExpireTime(LocalDateTime.now().plusMinutes(CODE_MINUTES));
        record.setUsed(0);
        emailCodeMapper.insert(record);

        try {
            mailService.sendResetCode(user.getEmail(), code, CODE_MINUTES);
        } catch (Exception e) {
            throw new BizException(500, "验证码邮件发送失败，请稍后重试");
        }
        return maskEmail(user.getEmail());
    }

    @Override
    public void resetPassword(String username, String code, String newPassword) {
        EmailCode record = emailCodeMapper.selectOne(Wrappers.<EmailCode>lambdaQuery()
                .eq(EmailCode::getUsername, username)
                .eq(EmailCode::getScene, "reset")
                .eq(EmailCode::getUsed, 0)
                .orderByDesc(EmailCode::getId)
                .last("LIMIT 1"));
        if (record == null) {
            throw new BizException(400, "请先获取验证码");
        }
        if (record.getExpireTime().isBefore(LocalDateTime.now())) {
            throw new BizException(400, "验证码已过期，请重新获取");
        }
        if (!record.getCode().equals(code == null ? "" : code.trim())) {
            throw new BizException(400, "验证码不正确");
        }

        SysUser user = userMapper.selectOne(Wrappers.<SysUser>lambdaQuery()
                .eq(SysUser::getUsername, username));
        if (user == null) {
            throw new BizException(404, "用户不存在");
        }

        int nextVersion = (user.getTokenVersion() == null ? 0 : user.getTokenVersion()) + 1;
        SysUser update = new SysUser();
        update.setId(user.getId());
        update.setPassword(passwordEncoder.encode(newPassword));
        update.setTokenVersion(nextVersion);
        userMapper.updateById(update);

        record.setUsed(1);
        emailCodeMapper.updateById(record);

        // 重置成功后顺带清掉登录失败计数
        loginAttemptService.onSuccess(username);
    }

    /** 脱敏邮箱：2162482090@qq.com -> 216****090@qq.com */
    private String maskEmail(String email) {
        int at = email.indexOf('@');
        if (at <= 0) {
            return "***";
        }
        String name = email.substring(0, at);
        String domain = email.substring(at);
        if (name.length() <= 4) {
            return name.charAt(0) + "***" + domain;
        }
        return name.substring(0, 3) + "****" + name.substring(name.length() - 3) + domain;
    }

    private UserLoginVO buildLoginVO(SysUser user) {
        UserLoginVO vo = new UserLoginVO();
        vo.setId(user.getId());
        int ver = user.getTokenVersion() == null ? 0 : user.getTokenVersion();
        vo.setToken(jwtUtil.generate(user.getId(), user.getUsername(), "user", ver));
        vo.setUsername(user.getUsername());
        vo.setNickname(user.getNickname());
        return vo;
    }
}
