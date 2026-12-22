package com.luoyang.museum.service.impl;

import com.luoyang.museum.common.BizException;
import com.luoyang.museum.service.FileStorageService;
import com.luoyang.museum.vo.UploadVO;
import lombok.extern.slf4j.Slf4j;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardCopyOption;
import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.Locale;
import java.util.Set;
import java.util.UUID;

@Slf4j
@Service
public class FileStorageServiceImpl implements FileStorageService {

    /** 只允许图片格式。名单之外的扩展名一律拒绝，防止被上传可执行文件 */
    private static final Set<String> ALLOWED_EXTENSIONS = Set.of("jpg", "jpeg", "png", "webp", "gif");

    @Value("${app.upload.dir}")
    private String uploadDir;

    @Value("${app.upload.url-prefix}")
    private String urlPrefix;

    @Override
    public UploadVO store(MultipartFile file) {
        if (file == null || file.isEmpty()) {
            throw new BizException(400, "请选择要上传的图片");
        }

        String originalName = file.getOriginalFilename() == null ? "" : file.getOriginalFilename();
        String extension = getExtension(originalName);
        if (!ALLOWED_EXTENSIONS.contains(extension)) {
            throw new BizException(400, "只支持 jpg / jpeg / png / webp / gif 格式");
        }

        // 用年月分目录，避免单个目录下文件过多
        String datePath = LocalDate.now().format(DateTimeFormatter.ofPattern("yyyy/MM"));
        Path directory = Paths.get(uploadDir).toAbsolutePath().normalize().resolve(datePath);

        // 文件名用 UUID 重新生成：客户端传来的文件名不可信，可能带 ../ 等危险字符
        String fileName = UUID.randomUUID().toString().replace("-", "") + "." + extension;
        Path target = directory.resolve(fileName);

        try {
            Files.createDirectories(directory);
            try (InputStream in = file.getInputStream()) {
                Files.copy(in, target, StandardCopyOption.REPLACE_EXISTING);
            }
        } catch (IOException e) {
            log.error("图片保存失败：{}", target, e);
            throw new BizException(500, "图片保存失败，请稍后再试");
        }

        UploadVO vo = new UploadVO();
        vo.setUrl(urlPrefix + "/" + datePath + "/" + fileName);
        vo.setOriginalName(originalName);
        vo.setSize(file.getSize());
        return vo;
    }

    private String getExtension(String fileName) {
        int dot = fileName.lastIndexOf('.');
        if (dot < 0 || dot == fileName.length() - 1) {
            return "";
        }
        return fileName.substring(dot + 1).toLowerCase(Locale.ROOT);
    }
}
