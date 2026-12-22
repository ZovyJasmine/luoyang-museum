package com.luoyang.museum.mapper;

import com.baomidou.mybatisplus.core.mapper.BaseMapper;
import com.baomidou.mybatisplus.core.metadata.IPage;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.luoyang.museum.dto.RelicQueryDTO;
import com.luoyang.museum.entity.Relic;
import com.luoyang.museum.vo.AdminRelicVO;
import com.luoyang.museum.vo.RelicDetailVO;
import com.luoyang.museum.vo.RelicListVO;
import org.apache.ibatis.annotations.Param;
import org.apache.ibatis.annotations.Select;
import org.apache.ibatis.annotations.Update;

import java.util.List;

/**
 * 文物数据访问接口。
 * 单表增删改查由 BaseMapper 提供；
 * 需要联表取"年代名称""文物分类名称"的查询写在 RelicMapper.xml 里。
 */
public interface RelicMapper extends BaseMapper<Relic> {

    /** 条件分页查询，结果已带朝代名与文物分类名 */
    IPage<RelicListVO> selectRelicPage(Page<RelicListVO> page, @Param("q") RelicQueryDTO query);

    /** 查询详情（不含图片、颜色、相关推荐） */
    RelicDetailVO selectRelicDetail(@Param("id") Long id);

    /** 相关推荐：同分类优先，其次同朝代，再按浏览量倒序 */
    List<RelicListVO> selectRelated(@Param("id") Long id,
                                    @Param("dynastyId") Long dynastyId,
                                    @Param("categoryId") Long categoryId,
                                    @Param("limit") int limit);

    /** 首页精选 */
    List<RelicListVO> selectFeatured(@Param("limit") int limit);

    /** 按偏移量取一条，用于"每日一物" */
    RelicListVO selectOneByOffset(@Param("offset") int offset);

    /** 后台分页查询：包含草稿，支持按状态筛选 */
    IPage<AdminRelicVO> selectAdminRelicPage(Page<AdminRelicVO> page,
                                             @Param("keyword") String keyword,
                                             @Param("status") Integer status);

    /** 我的收藏：按收藏时间倒序分页 */
    IPage<RelicListVO> selectFavoritePage(Page<RelicListVO> page, @Param("userId") Long userId);

    /** 地图用：一次取出所有上架文物的卡片字段 + 出土地 ID */
    List<RelicListVO> selectMapItems();


    /** 后台看板：总浏览量 */
    @Select("SELECT COALESCE(SUM(view_count), 0) FROM relic WHERE deleted = 0")
    Long selectTotalViews();

    /** 后台看板：浏览量 Top10 */
    @Select("SELECT r.name AS name, r.view_count AS value FROM relic r WHERE r.deleted = 0 ORDER BY r.view_count DESC, r.id ASC LIMIT 10")
    List<java.util.Map<String, Object>> selectTopRelics();

    /** 后台看板：分类分布 */
    @Select("SELECT c.name AS name, COUNT(*) AS value FROM relic r JOIN relic_category c ON c.id = r.category_id WHERE r.deleted = 0 GROUP BY c.name ORDER BY value DESC")
    List<java.util.Map<String, Object>> selectCategoryDist();

    /** 后台看板：出土地分布 Top10 */
    @Select("SELECT s.name AS name, COUNT(*) AS value FROM relic r JOIN relic_site s ON s.id = r.site_id WHERE r.deleted = 0 GROUP BY s.name ORDER BY value DESC, s.sort_no ASC LIMIT 10")
    List<java.util.Map<String, Object>> selectSiteDist();

    /** 后台看板：近 7 天访问趋势 */
    @Select("SELECT DATE_FORMAT(stat_date, '%m-%d') AS name, SUM(visit_count) AS value FROM visit_log WHERE stat_date >= DATE_SUB(CURDATE(), INTERVAL 6 DAY) GROUP BY stat_date ORDER BY stat_date")
    List<java.util.Map<String, Object>> selectVisitTrend();

    /** 记录一次详情访问（按天累加） */
    @Update("INSERT INTO visit_log (stat_date, relic_id, visit_count) VALUES (CURDATE(), #{id}, 1) ON DUPLICATE KEY UPDATE visit_count = visit_count + 1")
    int recordVisit(@Param("id") Long id);

    /** 浏览量 +1，用数据库自增避免并发覆盖 */
    int incrementViewCount(@Param("id") Long id);
}


