package com.luoyang.museum.service;

import com.luoyang.museum.dto.UserLoginDTO;
import com.luoyang.museum.dto.UserRegisterDTO;
import com.luoyang.museum.vo.UserLoginVO;
import com.luoyang.museum.vo.UserVO;

public interface UserAuthService {

    /** 注册成功直接返回令牌，省掉一次重复登录 */
    UserLoginVO register(UserRegisterDTO dto);

    UserLoginVO login(UserLoginDTO dto);

    UserVO profile(Long userId);

    /** 发送重置验证码，返回脱敏后的邮箱，如 216****090@qq.com */
    String sendResetCode(String username);

    /** 用验证码重置密码 */
    void resetPassword(String username, String code, String newPassword);
}
