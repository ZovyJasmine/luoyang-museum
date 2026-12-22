p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\service\impl\UserAuthServiceImpl.java"
s = open(p, encoding="utf-8").read()

if "sendResetCode" in s:
    print("已存在")
else:
    methods = '''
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

        SysUser update = new SysUser();
        update.setId(user.getId());
        update.setPassword(passwordEncoder.encode(newPassword));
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

'''
    marker = "    private UserLoginVO buildLoginVO(SysUser user) {"
    assert marker in s
    s = s.replace(marker, methods + marker, 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("两个重置方法已加入")