p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\service\impl\UserAuthServiceImpl.java"
s = open(p, encoding="utf-8").read()

# imports
s = s.replace("import com.luoyang.museum.entity.SysUser;",
              "import com.luoyang.museum.entity.EmailCode;\nimport com.luoyang.museum.entity.SysUser;", 1)
s = s.replace("import com.luoyang.museum.mapper.SysUserMapper;",
              "import com.luoyang.museum.mapper.EmailCodeMapper;\nimport com.luoyang.museum.mapper.SysUserMapper;", 1)
s = s.replace("import com.luoyang.museum.service.LoginAttemptService;",
              "import com.luoyang.museum.service.LoginAttemptService;\nimport com.luoyang.museum.service.MailService;", 1)
s = s.replace("import org.springframework.stereotype.Service;",
              "import org.springframework.stereotype.Service;\n\nimport java.time.Duration;\nimport java.time.LocalDateTime;\nimport java.util.concurrent.ThreadLocalRandom;", 1)

# 字段
s = s.replace("    private final LoginAttemptService loginAttemptService;",
              "    private final LoginAttemptService loginAttemptService;\n    private final EmailCodeMapper emailCodeMapper;\n    private final MailService mailService;", 1)

# 常量
s = s.replace("public class UserAuthServiceImpl implements UserAuthService {",
              "public class UserAuthServiceImpl implements UserAuthService {\n\n    private static final int CODE_MINUTES = 10;\n    private static final int SEND_INTERVAL_SECONDS = 60;", 1)

# 注册保存邮箱
s = s.replace("""        user.setStatus(1);
        userMapper.insert(user);""", """        String email = dto.getEmail() == null ? "" : dto.getEmail().trim();
        user.setEmail(email.isEmpty() ? null : email);
        user.setStatus(1);
        userMapper.insert(user);""", 1)

open(p, "w", encoding="utf-8", newline="").write(s)
print("UserAuthServiceImpl 基础部分已改")