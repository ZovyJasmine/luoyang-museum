p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\controller\SimilarController.java"
code = """package com.luoyang.museum.controller;

import com.luoyang.museum.common.Result;
import com.luoyang.museum.vo.RelicListVO;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/**
 * 相似文物推荐。
 * 复用 Python 侧的 bge 向量索引：同一批文物的语义向量做余弦相似度，
 * 比"同分类同朝代"更贴近内容本身。
 */
@Tag(name = "相似推荐", description = "看了这件还看")
@RestController
@RequestMapping("/api/relics")
public class SimilarController {

    @Value("${app.ai.base-url:http://127.0.0.1:8081}")
    private String aiBaseUrl;

    private final RestTemplate restTemplate = new RestTemplate();

    @Operation(summary = "相似文物", description = "按语义向量相似度返回最多 6 件")
    @GetMapping("/{id}/similar")
    @SuppressWarnings("unchecked")
    public Result<List<RelicListVO>> similar(@PathVariable Long id) {
        List<RelicListVO> out = new ArrayList<>();
        try {
            Map<?, ?> resp = restTemplate.getForObject(aiBaseUrl + "/similar/" + id, Map.class);
            if (resp == null) {
                return Result.ok(out);
            }
            List<Map<String, Object>> list = (List<Map<String, Object>>) resp.get("data");
            if (list == null) {
                return Result.ok(out);
            }
            for (Map<String, Object> m : list) {
                RelicListVO vo = new RelicListVO();
                vo.setId(Long.valueOf(String.valueOf(m.get("id"))));
                vo.setName((String) m.get("name"));
                vo.setDynastyName((String) m.get("dynastyName"));
                vo.setCategoryName((String) m.get("categoryName"));
                vo.setCoverUrl((String) m.get("coverUrl"));
                vo.setSummary((String) m.get("summary"));
                out.add(vo);
            }
        } catch (Exception e) {
            // 推荐服务不可用时返回空列表，不影响详情页主体
            return Result.ok(out);
        }
        return Result.ok(out);
    }
}
"""
open(p, "w", encoding="utf-8", newline="").write(code)
print("SimilarController 已生成")