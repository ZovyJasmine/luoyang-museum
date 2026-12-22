import os
B = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum"
def w(rel, s):
    p = os.path.join(B, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("写入", rel)

w(r"entity\LoginAttempt.java", """package com.luoyang.museum.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/** 登录失败记录：同一用户名连续失败 5 次锁定 60 秒。 */
@Data
@TableName("login_attempt")
public class LoginAttempt {

    @TableId(type = IdType.AUTO)
    private Long id;

    /** 用户名（attemptType=username 时）或 IP */
    private String identifier;

    private String attemptType;

    private Integer failCount;

    private LocalDateTime lockUntil;

    private LocalDateTime updateTime;
}
""")

w(r"mapper\LoginAttemptMapper.java", """package com.luoyang.museum.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.luoyang.museum.entity.LoginAttempt;

public interface LoginAttemptMapper extends BaseMapper<LoginAttempt> {
}
""")

w(r"service\LoginAttemptService.java", """package com.luoyang.museum.service;

/** 登录失败限制：连续 5 次失败锁定 60 秒。 */
public interface LoginAttemptService {

    /** 未锁定则直接返回；已锁定抛 429 并提示剩余秒数 */
    void checkNotLocked(String username);

    /** 记录一次失败，返回剩余可尝试次数（0 表示刚被锁定） */
    int onFailure(String username);

    /** 登录成功清零 */
    void onSuccess(String username);
}
""")

w(r"service\impl\LoginAttemptServiceImpl.java", """package com.luoyang.museum.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.luoyang.museum.common.BizException;
import com.luoyang.museum.entity.LoginAttempt;
import com.luoyang.museum.mapper.LoginAttemptMapper;
import com.luoyang.museum.service.LoginAttemptService;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.Duration;
import java.time.LocalDateTime;

@Service
@RequiredArgsConstructor
public class LoginAttemptServiceImpl implements LoginAttemptService {

    private static final int MAX_FAIL = 5;
    private static final int LOCK_SECONDS = 60;
    private static final String TYPE = "username";

    private final LoginAttemptMapper attemptMapper;

    @Override
    public void checkNotLocked(String username) {
        LoginAttempt record = find(username);
        if (record == null || record.getLockUntil() == null) {
            return;
        }
        LocalDateTime now = LocalDateTime.now();
        if (record.getLockUntil().isAfter(now)) {
            long seconds = Duration.between(now, record.getLockUntil()).getSeconds() + 1;
            throw new BizException(429, "尝试次数过多，请 " + seconds + " 秒后再试");
        }
    }

    @Override
    public int onFailure(String username) {
        LocalDateTime now = LocalDateTime.now();
        LoginAttempt record = find(username);
        if (record == null) {
            record = new LoginAttempt();
            record.setIdentifier(username);
            record.setAttemptType(TYPE);
            record.setFailCount(0);
            attemptMapper.insert(record);
        }

        // 上一轮锁定已过期，重新计数
        if (record.getLockUntil() != null && record.getLockUntil().isBefore(now)) {
            record.setFailCount(0);
            record.setLockUntil(null);
        }

        int count = (record.getFailCount() == null ? 0 : record.getFailCount()) + 1;
        record.setFailCount(count);

        int remaining = MAX_FAIL - count;
        if (remaining <= 0) {
            record.setLockUntil(now.plusSeconds(LOCK_SECONDS));
            remaining = 0;
        }
        attemptMapper.updateById(record);
        return remaining;
    }

    @Override
    public void onSuccess(String username) {
        LoginAttempt record = find(username);
        if (record != null) {
            attemptMapper.deleteById(record.getId());
        }
    }

    private LoginAttempt find(String username) {
        return attemptMapper.selectOne(Wrappers.<LoginAttempt>lambdaQuery()
                .eq(LoginAttempt::getAttemptType, TYPE)
                .eq(LoginAttempt::getIdentifier, username));
    }
}
""")