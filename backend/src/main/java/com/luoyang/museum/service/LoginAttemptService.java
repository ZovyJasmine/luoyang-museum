package com.luoyang.museum.service;

/** 登录失败限制：连续 5 次失败锁定 60 秒。 */
public interface LoginAttemptService {

    /** 未锁定则直接返回；已锁定抛 429 并提示剩余秒数 */
    void checkNotLocked(String username);

    /** 记录一次失败，返回剩余可尝试次数（0 表示刚被锁定） */
    int onFailure(String username);

    /** 登录成功清零 */
    void onSuccess(String username);
}
