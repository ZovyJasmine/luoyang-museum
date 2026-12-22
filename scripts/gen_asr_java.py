p = r"D:\毕业设计\backend\src\main\java\com\luoyang\museum\controller\AsrController.java"
code = """package com.luoyang.museum.controller;

import com.luoyang.museum.common.BizException;
import com.luoyang.museum.common.Result;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.client.RestTemplate;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.util.List;
import java.util.Map;

/**
 * 语音识别与识别结果候选词。
 *
 * 前端录音后上传，由 Python 的本地 Whisper 转写；
 * 转写结果可能把「母鼓铜方罍」听成「母骨童方雷」，
 * 再用拼音匹配给出候选让用户确认（见 /relics/name-suggest）。
 */
@Tag(name = "语音", description = "语音转文字与候选词")
@RestController
@RequiredArgsConstructor
public class AsrController {

    @Value("${app.ai.base-url:http://127.0.0.1:8081}")
    private String aiBaseUrl;

    private final RestTemplate restTemplate = new RestTemplate();

    @Operation(summary = "语音转文字", description = "上传 webm/wav 音频，返回识别文本")
    @PostMapping("/api/asr")
    public Result<Map<String, Object>> asr(@RequestParam("file") MultipartFile file) {
        if (file == null || file.isEmpty()) {
            throw new BizException(400, "没有收到音频");
        }
        if (file.getSize() > 20 * 1024 * 1024) {
            throw new BizException(400, "音频不能超过 20MB");
        }
        byte[] bytes;
        try {
            bytes = file.getBytes();
        } catch (IOException e) {
            throw new BizException(500, "读取音频失败");
        }

        MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
        body.add("file", new ByteArrayResource(bytes) {
            @Override
            public String getFilename() {
                return "voice.webm";
            }
        });
        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.MULTIPART_FORM_DATA);

        Map<?, ?> resp;
        try {
            ResponseEntity<Map> entity = restTemplate.postForEntity(
                    aiBaseUrl + "/asr", new HttpEntity<>(body, headers), Map.class);
            resp = entity.getBody();
        } catch (Exception e) {
            throw new BizException(503, "语音识别服务未启动");
        }
        if (resp == null || !"200".equals(String.valueOf(resp.get("code")))) {
            throw new BizException(500, "语音识别失败，请重试");
        }
        @SuppressWarnings("unchecked")
        Map<String, Object> data = (Map<String, Object>) resp.get("data");
        return Result.ok(data);
    }

    @Operation(summary = "识别结果候选词", description = "用拼音相似度匹配文物名/地名，给用户确认")
    @GetMapping("/api/relics/name-suggest")
    @SuppressWarnings("unchecked")
    public Result<List<Map<String, Object>>> nameSuggest(@RequestParam String text) {
        if (text == null || text.isBlank()) {
            return Result.ok(List.of());
        }
        Map<?, ?> resp;
        try {
            resp = restTemplate.getForObject(
                    aiBaseUrl + "/suggest?text={t}", Map.class, text);
        } catch (Exception e) {
            return Result.ok(List.of());
        }
        if (resp == null) {
            return Result.ok(List.of());
        }
        List<Map<String, Object>> data = (List<Map<String, Object>>) resp.get("data");
        return Result.ok(data == null ? List.of() : data);
    }
}
"""
open(p, "w", encoding="utf-8", newline="").write(code)
print("AsrController 已生成")