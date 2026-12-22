# -*- coding: utf-8 -*-
p = r'D:\毕业设计\backend\src\main\java\com\luoyang\museum\controller\RecognizeController.java'
code = '''package com.luoyang.museum.controller;

import com.luoyang.museum.common.BizException;
import com.luoyang.museum.common.Result;
import io.swagger.v3.oas.annotations.Operation;
import io.swagger.v3.oas.annotations.tags.Tag;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.util.LinkedMultiValueMap;
import org.springframework.util.MultiValueMap;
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
 * 拍照识别接口。
 * 前端只访问本服务（8080），由这里把图片转发给本机的 Python 识别服务（8081），
 * 识别服务用 CLIP 视觉特征与 63 件馆藏图比对，返回最相似的 5 件。
 */
@Tag(name = "拍照识别", description = "上传图片识别馆藏文物")
@RestController
@RequestMapping("/api/recognize")
@RequiredArgsConstructor
public class RecognizeController {

    /** Python 识别服务地址，可在 application.yml 里用 app.ai.recognize-url 覆盖 */
    @Value("${app.ai.recognize-url:http://127.0.0.1:8081/recognize}")
    private String recognizeUrl;

    private final RestTemplate restTemplate = new RestTemplate();

    @Operation(summary = "上传图片识别文物", description = "返回最相似的前 5 件，score 为余弦相似度")
    @PostMapping
    public Result<List<Map<String, Object>>> recognize(@RequestParam("file") MultipartFile file) {
        if (file == null || file.isEmpty()) {
            throw new BizException(400, "请先选择一张图片");
        }
        if (file.getSize() > 10 * 1024 * 1024) {
            throw new BizException(400, "图片不能超过 10MB");
        }

        byte[] bytes;
        try {
            bytes = file.getBytes();
        } catch (IOException e) {
            throw new BizException(500, "读取图片失败");
        }

        MultiValueMap<String, Object> body = new LinkedMultiValueMap<>();
        body.add("file", new ByteArrayResource(bytes) {
            @Override
            public String getFilename() {
                return "upload.jpg";
            }
        });

        HttpHeaders headers = new HttpHeaders();
        headers.setContentType(MediaType.MULTIPART_FORM_DATA);

        Map<?, ?> resp;
        try {
            ResponseEntity<Map> entity = restTemplate.postForEntity(
                    recognizeUrl, new HttpEntity<>(body, headers), Map.class);
            resp = entity.getBody();
        } catch (Exception e) {
            throw new BizException(503, "识别服务未启动，请先运行 ai-service/app.py");
        }

        if (resp == null || !"200".equals(String.valueOf(resp.get("code")))) {
            throw new BizException(500, "识别失败，请换一张图片试试");
        }

        @SuppressWarnings("unchecked")
        List<Map<String, Object>> data = (List<Map<String, Object>>) resp.get("data");
        return Result.ok(data);
    }
}
'''
open(p,'w',encoding='utf-8',newline='').write(code)
print('RecognizeController.java 已生成')