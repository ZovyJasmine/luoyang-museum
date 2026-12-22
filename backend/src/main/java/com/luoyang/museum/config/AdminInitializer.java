package com.luoyang.museum.config;

import com.luoyang.museum.entity.SysAdmin;
import com.luoyang.museum.mapper.SysAdminMapper;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.CommandLineRunner;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;

/**
 * 首次启动时创建后台管理员账号。
 *
 * 为什么不用 SQL 脚本插入：BCrypt 密文里带随机盐，写死在 SQL 里等于把默认密码
 * 公开在代码仓库中。改成"从配置读取初始密码、只在账号表为空时创建"，密码就只留在
 * 你本机的 application-local.yml 里。
 */
@Slf4j
@Component
@RequiredArgsConstructor
public class AdminInitializer implements CommandLineRunner {

    /** 与 application-local.yml 中的占位文本保持一致 */
    private static final String PLACEHOLDER = "请改成你自己的后台密码";

    private final SysAdminMapper adminMapper;
    private final PasswordEncoder passwordEncoder;

    @Value("${app.admin.init-username:admin}")
    private String username;

    @Value("${app.admin.init-password:}")
    private String password;

    @Override
    public void run(String... args) {
        Long count = adminMapper.selectCount(null);
        if (count != null && count > 0) {
            // 已经有账号就不再插手，避免每次重启都把密码重置
            return;
        }

        if (!StringUtils.hasText(password) || PLACEHOLDER.equals(password.trim())) {
            log.warn("尚未创建后台账号：请把 application-local.yml 中 app.admin.init-password 改成你的后台密码，然后重启一次");
            return;
        }
        if (password.trim().length() < 6) {
            log.warn("后台初始密码长度不足 6 位，已跳过创建");
            return;
        }

        SysAdmin admin = new SysAdmin();
        admin.setUsername(username);
        admin.setPassword(passwordEncoder.encode(password.trim()));
        admin.setNickname("管理员");
        admin.setStatus(1);
        adminMapper.insert(admin);
        log.info("已创建后台管理员账号：{}（密码取自本地配置）", username);
    }
}
