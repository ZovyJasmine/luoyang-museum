p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\service\impl\UserAuthServiceImpl.java"
s = open(p, encoding="utf-8").read()

s = s.replace("import com.luoyang.museum.service.UserAuthService;",
              "import com.luoyang.museum.service.LoginAttemptService;\nimport com.luoyang.museum.service.UserAuthService;", 1)
s = s.replace("    private final JwtUtil jwtUtil;",
              "    private final JwtUtil jwtUtil;\n    private final LoginAttemptService loginAttemptService;", 1)

old = """    @Override
    public UserLoginVO login(UserLoginDTO dto) {
        SysUser user = userMapper.selectOne(Wrappers.<SysUser>lambdaQuery()
                .eq(SysUser::getUsername, dto.getUsername().trim()));
        if (user == null || !passwordEncoder.matches(dto.getPassword(), user.getPassword())) {
            throw new BizException(401, "用户名或密码错误");
        }
        if (user.getStatus() == null || user.getStatus() != 1) {
            throw new BizException(403, "该账号已被禁用");
        }
        return buildLoginVO(user);
    }"""
new = """    @Override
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
        return buildLoginVO(user);
    }"""
assert old in s
s = s.replace(old, new, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("登录已接入失败限流")