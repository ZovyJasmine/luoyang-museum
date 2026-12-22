package com.luoyang.museum.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.luoyang.museum.common.BizException;
import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.entity.ChatSession;
import com.luoyang.museum.entity.EmailCode;
import com.luoyang.museum.entity.LoginAttempt;
import com.luoyang.museum.entity.SysUser;
import com.luoyang.museum.entity.UserBehavior;
import com.luoyang.museum.entity.UserFavorite;
import com.luoyang.museum.mapper.ChatSessionMapper;
import com.luoyang.museum.mapper.EmailCodeMapper;
import com.luoyang.museum.mapper.LoginAttemptMapper;
import com.luoyang.museum.mapper.SysUserMapper;
import com.luoyang.museum.mapper.UserBehaviorMapper;
import com.luoyang.museum.mapper.UserFavoriteMapper;
import com.luoyang.museum.service.AdminUserService;
import com.luoyang.museum.service.AuditService;
import com.luoyang.museum.vo.AdminUserVO;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.security.SecureRandom;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

@Service
@RequiredArgsConstructor
public class AdminUserServiceImpl implements AdminUserService {

    private static final String CHARS = "abcdefghjkmnpqrstuvwxyz23456789";

    /** 允许的角色，写死成白名单，避免前端传任意字符串进库 */
    private static final Set<String> ROLES = Set.of("USER", "EDITOR", "ADMIN");

    private final SysUserMapper userMapper;
    private final UserFavoriteMapper favoriteMapper;
    private final UserBehaviorMapper behaviorMapper;
    private final ChatSessionMapper chatSessionMapper;
    private final EmailCodeMapper emailCodeMapper;
    private final LoginAttemptMapper loginAttemptMapper;
    private final PasswordEncoder passwordEncoder;
    private final AuditService auditService;

    @Override
    public PageResult<AdminUserVO> page(int page, int size, String keyword, String role, Integer status) {
        Page<AdminUserVO> mpPage = new Page<>(Math.max(1, page), Math.min(50, Math.max(1, size)));
        String kw = (keyword == null || keyword.isBlank()) ? null : keyword.trim();
        String r = (role == null || role.isBlank()) ? null : role.trim().toUpperCase();
        return PageResult.of(userMapper.selectAdminUserPage(mpPage, kw, r, status));
    }

    @Override
    public Map<String, Object> stats() {
        Map<String, Object> raw = userMapper.selectStats();
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("total", toLong(raw == null ? null : raw.get("total")));
        out.put("active", toLong(raw == null ? null : raw.get("active")));
        out.put("disabled", toLong(raw == null ? null : raw.get("disabled")));
        out.put("editor", toLong(raw == null ? null : raw.get("editor")));
        out.put("admin", toLong(raw == null ? null : raw.get("adminCount")));
        return out;
    }

    @Override
    public Map<String, Object> detail(Long id) {
        SysUser user = require(id);
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("id", user.getId());
        out.put("username", user.getUsername());
        out.put("nickname", user.getNickname());
        out.put("email", user.getEmail());
        out.put("role", user.getRole());
        out.put("remark", user.getRemark());
        out.put("status", user.getStatus());
        out.put("loginCount", user.getLoginCount());
        out.put("createTime", fmt(user.getCreateTime()));
        out.put("lastLoginTime", fmt(user.getLastLoginTime()));
        out.put("favoriteCount", count(favoriteMapper.selectCount(
                Wrappers.<UserFavorite>lambdaQuery().eq(UserFavorite::getUserId, id))));
        out.put("behaviorCount", count(behaviorMapper.selectCount(
                Wrappers.<UserBehavior>lambdaQuery().eq(UserBehavior::getUserId, id))));
        out.put("chatSessionCount", count(chatSessionMapper.selectCount(
                Wrappers.<ChatSession>lambdaQuery().eq(ChatSession::getUserId, id))));
        return out;
    }

    @Override
    public void updateStatus(Long id, Integer status) {
        if (status == null || (status != 0 && status != 1)) {
            throw new BizException(400, "状态值不合法");
        }
        SysUser user = require(id);
        if (status == 0) {
            assertNotLastAdmin(user, "不能禁用最后一个超级管理员");
        }
        SysUser update = new SysUser();
        update.setId(id);
        update.setStatus(status);
        // 禁用时把令牌版本 +1，让该用户已登录的会话立即失效
        if (status == 0) {
            update.setTokenVersion(nvl(user.getTokenVersion()) + 1);
        }
        userMapper.updateById(update);
        auditService.log("用户", status == 1 ? "启用" : "禁用",
                "用户 " + user.getUsername() + "（ID " + id + "）",
                status == 1 ? null : "已同时让该用户的登录态失效");
    }

    @Override
    public int batchStatus(List<Long> ids, Integer status) {
        if (ids == null || ids.isEmpty()) {
            throw new BizException(400, "请先选择用户");
        }
        if (status == null || (status != 0 && status != 1)) {
            throw new BizException(400, "状态值不合法");
        }
        int done = 0;
        for (Long id : ids) {
            updateStatus(id, status);
            done++;
        }
        return done;
    }

    @Override
    public void updateRole(Long id, String role) {
        String r = role == null ? "" : role.trim().toUpperCase();
        if (!ROLES.contains(r)) {
            throw new BizException(400, "角色只能是 USER / EDITOR / ADMIN");
        }
        SysUser user = require(id);
        if (r.equals(user.getRole())) {
            return;
        }
        if (!"ADMIN".equals(r)) {
            assertNotLastAdmin(user, "系统至少要保留一个超级管理员");
        }
        SysUser update = new SysUser();
        update.setId(id);
        update.setRole(r);
        // 角色变化后让旧令牌失效，用户需要重新登录才会拿到新权限
        update.setTokenVersion(nvl(user.getTokenVersion()) + 1);
        userMapper.updateById(update);
        auditService.log("用户", "修改角色", "用户 " + user.getUsername() + "（ID " + id + "）",
                (user.getRole() == null ? "USER" : user.getRole()) + " → " + r);
    }

    @Override
    public void updateProfile(Long id, String nickname, String email, String remark) {
        SysUser user = require(id);
        String nick = nickname == null ? null : nickname.trim();
        String mail = email == null ? null : email.trim();
        String note = remark == null ? null : remark.trim();
        if (nick != null && nick.length() > 50) {
            throw new BizException(400, "昵称不能超过 50 个字符");
        }
        if (mail != null && !mail.isEmpty() && !mail.matches("^[\\w.+-]+@[\\w-]+(\\.[\\w-]+)+$")) {
            throw new BizException(400, "邮箱格式不正确");
        }
        if (note != null && note.length() > 200) {
            throw new BizException(400, "备注不能超过 200 个字符");
        }
        SysUser update = new SysUser();
        update.setId(id);
        update.setNickname(nick);
        update.setEmail(mail == null || mail.isEmpty() ? null : mail);
        update.setRemark(note == null || note.isEmpty() ? null : note);
        userMapper.updateById(update);
        auditService.log("用户", "修改资料", "用户 " + user.getUsername() + "（ID " + id + "）",
                "昵称 " + update.getNickname() + "，邮箱 " + update.getEmail() + "，备注 " + update.getRemark());
        // 邮箱变更后清掉旧的验证码记录，避免拿旧邮箱的验证码重置密码
        if (mail != null && !mail.equals(user.getEmail())) {
            emailCodeMapper.delete(Wrappers.<EmailCode>lambdaQuery().eq(EmailCode::getUsername, user.getUsername()));
        }
    }

    @Override
    public String resetPassword(Long id) {
        SysUser user = require(id);
        String pwd = randomPassword(8);
        SysUser update = new SysUser();
        update.setId(id);
        update.setPassword(passwordEncoder.encode(pwd));
        update.setTokenVersion(nvl(user.getTokenVersion()) + 1);
        userMapper.updateById(update);
        auditService.log("用户", "重置密码", "用户 " + user.getUsername() + "（ID " + id + "）",
                "旧登录态已失效");
        return pwd;
    }

    @Override
    @Transactional
    public void delete(Long id) {
        SysUser user = require(id);
        assertNotLastAdmin(user, "不能删除最后一个超级管理员");
        favoriteMapper.delete(Wrappers.<UserFavorite>lambdaQuery().eq(UserFavorite::getUserId, id));
        behaviorMapper.delete(Wrappers.<UserBehavior>lambdaQuery().eq(UserBehavior::getUserId, id));
        // 行为记录里没有外键，删掉用户后一起清理，避免脏数据影响推荐
        emailCodeMapper.delete(Wrappers.<EmailCode>lambdaQuery().eq(EmailCode::getUsername, user.getUsername()));
        loginAttemptMapper.delete(Wrappers.<LoginAttempt>lambdaQuery()
                .eq(LoginAttempt::getAttemptType, "username")
                .eq(LoginAttempt::getIdentifier, user.getUsername()));
        userMapper.deleteById(id);
        auditService.log("用户", "删除用户", "用户 " + user.getUsername() + "（ID " + id + "）",
                "同时清理了收藏、行为记录与验证码");
    }

    @Override
    public String exportCsv(String keyword, String role, Integer status) {
        Page<AdminUserVO> mpPage = new Page<>(1, 5000);
        String kw = (keyword == null || keyword.isBlank()) ? null : keyword.trim();
        String r = (role == null || role.isBlank()) ? null : role.trim().toUpperCase();
        List<AdminUserVO> list = userMapper.selectAdminUserPage(mpPage, kw, r, status).getRecords();
        StringBuilder sb = new StringBuilder();
        sb.append("ID,用户名,昵称,邮箱,角色,状态,收藏数,累计登录,注册时间,最近登录\n");
        for (AdminUserVO u : list) {
            sb.append(csv(u.getId())).append(',')
              .append(csv(u.getUsername())).append(',')
              .append(csv(u.getNickname())).append(',')
              .append(csv(u.getEmail())).append(',')
              .append(csv(roleName(u.getRole()))).append(',')
              .append(csv(u.getStatus() != null && u.getStatus() == 1 ? "正常" : "已禁用")).append(',')
              .append(csv(u.getFavoriteCount())).append(',')
              .append(csv(u.getLoginCount())).append(',')
              .append(csv(fmt(u.getCreateTime()))).append(',')
              .append(csv(fmt(u.getLastLoginTime()))).append('\n');
        }
        return sb.toString();
    }

    /* ---------------- 内部工具 ---------------- */

    private SysUser require(Long id) {
        SysUser user = userMapper.selectById(id);
        if (user == null) {
            throw new BizException(404, "用户不存在");
        }
        return user;
    }

    /** 最后一个超级管理员不能被降级、禁用或删除，否则没人能再管用户 */
    private void assertNotLastAdmin(SysUser user, String message) {
        if (!"ADMIN".equals(user.getRole())) {
            return;
        }
        Long adminCount = userMapper.selectCount(Wrappers.<SysUser>lambdaQuery().eq(SysUser::getRole, "ADMIN"));
        if (adminCount != null && adminCount <= 1) {
            throw new BizException(400, message);
        }
    }

    private static int nvl(Integer v) {
        return v == null ? 0 : v;
    }

    private static long count(Long v) {
        return v == null ? 0L : v;
    }

    private static long toLong(Object v) {
        return v instanceof Number n ? n.longValue() : 0L;
    }

    private static String fmt(java.time.LocalDateTime t) {
        return t == null ? null : t.format(DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss"));
    }

    private static String roleName(String role) {
        return switch (role == null ? "" : role) {
            case "ADMIN" -> "超级管理员";
            case "EDITOR" -> "内容管理员";
            default -> "普通用户";
        };
    }

    /** CSV 转义：内容里出现逗号、引号、换行时用双引号包起来 */
    private static String csv(Object v) {
        if (v == null) {
            return "";
        }
        String s = String.valueOf(v);
        if (s.contains(",") || s.contains("\"") || s.contains("\n")) {
            return "\"" + s.replace("\"", "\"\"") + "\"";
        }
        return s;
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
