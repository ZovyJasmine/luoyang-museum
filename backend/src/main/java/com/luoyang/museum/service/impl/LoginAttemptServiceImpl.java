package com.luoyang.museum.service.impl;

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
