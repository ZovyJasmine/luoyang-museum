B = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum"
NL = chr(10)

# 1) 统计加权
p = B + r"\mapper\UserBehaviorMapper.java"
s = open(p, encoding="utf-8").read()
old = ("    @Select(\"SELECT category_id AS categoryId, COUNT(*) AS score FROM user_behavior \"")
new = ("    @Select(\"SELECT category_id AS categoryId, \"")
assert old in s
s = s.replace(old, new, 1)
old2 = ("            + \"WHERE user_id = #{userId} AND category_id IS NOT NULL \"")
new2 = ("            + \"SUM(CASE WHEN behavior_type = 'favorite' THEN 3 ELSE 1 END) AS score \"\n"
        "            + \"FROM user_behavior WHERE user_id = #{userId} AND category_id IS NOT NULL \"")
assert old2 in s
s = s.replace(old2, new2, 1)
open(p, "w", encoding="utf-8", newline="").write(s)
print("偏好统计已加权（收藏×3）")

# 2) 收藏时记录行为、取消时删除
p = B + r"\service\impl\FavoriteServiceImpl.java"
s = open(p, encoding="utf-8").read()
if "UserBehaviorMapper" not in s:
    s = s.replace("import com.luoyang.museum.mapper.RelicMapper;",
                  "import com.luoyang.museum.entity.UserBehavior;" + NL +
                  "import com.luoyang.museum.mapper.RelicMapper;" + NL +
                  "import com.luoyang.museum.mapper.UserBehaviorMapper;", 1)
    s = s.replace("    private final RelicMapper relicMapper;",
                  "    private final RelicMapper relicMapper;" + NL +
                  "    private final UserBehaviorMapper behaviorMapper;", 1)

    old3 = """        UserFavorite fav = new UserFavorite();
        fav.setUserId(userId);
        fav.setRelicId(relicId);
        favoriteMapper.insert(fav);"""
    new3 = """        UserFavorite fav = new UserFavorite();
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
        behaviorMapper.insert(b);"""
    assert old3 in s
    s = s.replace(old3, new3, 1)

    old4 = """        favoriteMapper.delete(Wrappers.<UserFavorite>lambdaQuery()
                .eq(UserFavorite::getUserId, userId)
                .eq(UserFavorite::getRelicId, relicId));"""
    new4 = """        favoriteMapper.delete(Wrappers.<UserFavorite>lambdaQuery()
                .eq(UserFavorite::getUserId, userId)
                .eq(UserFavorite::getRelicId, relicId));
        // 取消收藏时同步撤掉这条行为，避免偏好被历史收藏一直拉偏
        behaviorMapper.delete(Wrappers.<UserBehavior>lambdaQuery()
                .eq(UserBehavior::getUserId, userId)
                .eq(UserBehavior::getBehaviorType, "favorite")
                .eq(UserBehavior::getRelicId, relicId));"""
    assert old4 in s
    s = s.replace(old4, new4, 1)
    open(p, "w", encoding="utf-8", newline="").write(s)
    print("收藏已接入行为记录")