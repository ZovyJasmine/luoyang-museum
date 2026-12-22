import os
B = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum"
def w(rel, s):
    p = os.path.join(B, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("写入", rel)

w(r"service\UserAuthService.java", """package com.luoyang.museum.service;

import com.luoyang.museum.dto.UserLoginDTO;
import com.luoyang.museum.dto.UserRegisterDTO;
import com.luoyang.museum.vo.UserLoginVO;
import com.luoyang.museum.vo.UserVO;

public interface UserAuthService {

    /** 注册成功直接返回令牌，省掉一次重复登录 */
    UserLoginVO register(UserRegisterDTO dto);

    UserLoginVO login(UserLoginDTO dto);

    UserVO profile(Long userId);
}
""")

w(r"service\impl\UserAuthServiceImpl.java", """package com.luoyang.museum.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.luoyang.museum.common.BizException;
import com.luoyang.museum.dto.UserLoginDTO;
import com.luoyang.museum.dto.UserRegisterDTO;
import com.luoyang.museum.entity.SysUser;
import com.luoyang.museum.entity.UserFavorite;
import com.luoyang.museum.mapper.SysUserMapper;
import com.luoyang.museum.mapper.UserFavoriteMapper;
import com.luoyang.museum.service.UserAuthService;
import com.luoyang.museum.util.JwtUtil;
import com.luoyang.museum.vo.UserLoginVO;
import com.luoyang.museum.vo.UserVO;
import lombok.RequiredArgsConstructor;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class UserAuthServiceImpl implements UserAuthService {

    private final SysUserMapper userMapper;
    private final UserFavoriteMapper favoriteMapper;
    private final PasswordEncoder passwordEncoder;
    private final JwtUtil jwtUtil;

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
        user.setStatus(1);
        userMapper.insert(user);

        return buildLoginVO(user);
    }

    @Override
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

    private UserLoginVO buildLoginVO(SysUser user) {
        UserLoginVO vo = new UserLoginVO();
        vo.setToken(jwtUtil.generate(user.getId(), user.getUsername(), "user"));
        vo.setUsername(user.getUsername());
        vo.setNickname(user.getNickname());
        return vo;
    }
}
""")

w(r"service\FavoriteService.java", """package com.luoyang.museum.service;

import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.vo.RelicListVO;

public interface FavoriteService {

    void add(Long userId, Long relicId);

    void remove(Long userId, Long relicId);

    boolean exists(Long userId, Long relicId);

    PageResult<RelicListVO> page(Long userId, int page, int size);

    long count(Long userId);
}
""")

w(r"service\impl\FavoriteServiceImpl.java", """package com.luoyang.museum.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.luoyang.museum.common.BizException;
import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.entity.Relic;
import com.luoyang.museum.entity.UserFavorite;
import com.luoyang.museum.mapper.RelicMapper;
import com.luoyang.museum.mapper.UserFavoriteMapper;
import com.luoyang.museum.service.FavoriteService;
import com.luoyang.museum.vo.RelicListVO;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

@Service
@RequiredArgsConstructor
public class FavoriteServiceImpl implements FavoriteService {

    private final UserFavoriteMapper favoriteMapper;
    private final RelicMapper relicMapper;

    @Override
    public void add(Long userId, Long relicId) {
        Relic relic = relicMapper.selectById(relicId);
        if (relic == null || !Integer.valueOf(1).equals(relic.getStatus())) {
            throw new BizException(404, "文物不存在或已下架");
        }
        Long exists = favoriteMapper.selectCount(Wrappers.<UserFavorite>lambdaQuery()
                .eq(UserFavorite::getUserId, userId)
                .eq(UserFavorite::getRelicId, relicId));
        if (exists != null && exists > 0) {
            return; // 已收藏，幂等处理
        }
        UserFavorite fav = new UserFavorite();
        fav.setUserId(userId);
        fav.setRelicId(relicId);
        favoriteMapper.insert(fav);
    }

    @Override
    public void remove(Long userId, Long relicId) {
        favoriteMapper.delete(Wrappers.<UserFavorite>lambdaQuery()
                .eq(UserFavorite::getUserId, userId)
                .eq(UserFavorite::getRelicId, relicId));
    }

    @Override
    public boolean exists(Long userId, Long relicId) {
        Long count = favoriteMapper.selectCount(Wrappers.<UserFavorite>lambdaQuery()
                .eq(UserFavorite::getUserId, userId)
                .eq(UserFavorite::getRelicId, relicId));
        return count != null && count > 0;
    }

    @Override
    public PageResult<RelicListVO> page(Long userId, int page, int size) {
        Page<RelicListVO> mpPage = new Page<>(Math.max(1, page), Math.min(50, Math.max(1, size)));
        return PageResult.of(relicMapper.selectFavoritePage(mpPage, userId));
    }

    @Override
    public long count(Long userId) {
        Long count = favoriteMapper.selectCount(Wrappers.<UserFavorite>lambdaQuery()
                .eq(UserFavorite::getUserId, userId));
        return count == null ? 0L : count;
    }
}
""")