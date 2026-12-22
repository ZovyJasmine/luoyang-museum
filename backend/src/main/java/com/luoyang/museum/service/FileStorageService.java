package com.luoyang.museum.service;

import com.luoyang.museum.vo.UploadVO;
import org.springframework.web.multipart.MultipartFile;

public interface FileStorageService {

    /** 保存图片，返回可访问的相对地址 */
    UploadVO store(MultipartFile file);
}
