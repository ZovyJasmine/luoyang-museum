package com.luoyang.museum.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.luoyang.museum.common.BizException;
import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.entity.Relic;
import com.luoyang.museum.entity.UserFavorite;
import com.luoyang.museum.entity.UserBehavior;
import com.luoyang.museum.mapper.RelicMapper;
import com.luoyang.museum.mapper.UserBehaviorMapper;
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
    private final UserBehaviorMapper behaviorMapper;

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

        // 收藏是强信号，统计时按 3 倍计入分类偏好
        UserBehavior b = new UserBehavior();
        b.setUserId(userId);
        b.setBehaviorType("favorite");
        b.setRelicId(relicId);
        b.setDynastyId(relic.getDynastyId());
        b.setCategoryId(relic.getCategoryId());
        behaviorMapper.insert(b);
    }

    @Override
    public void remove(Long userId, Long relicId) {
        favoriteMapper.delete(Wrappers.<UserFavorite>lambdaQuery()
                .eq(UserFavorite::getUserId, userId)
                .eq(UserFavorite::getRelicId, relicId));
        // 取消收藏时同步撤掉这条行为，避免偏好被历史收藏一直拉偏
        behaviorMapper.delete(Wrappers.<UserBehavior>lambdaQuery()
                .eq(UserBehavior::getUserId, userId)
                .eq(UserBehavior::getBehaviorType, "favorite")
                .eq(UserBehavior::getRelicId, relicId));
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
