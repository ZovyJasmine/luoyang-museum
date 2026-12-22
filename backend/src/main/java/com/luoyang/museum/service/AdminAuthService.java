package com.luoyang.museum.service;

import com.luoyang.museum.dto.AdminLoginDTO;
import com.luoyang.museum.vo.AdminLoginVO;

public interface AdminAuthService {

    AdminLoginVO login(AdminLoginDTO dto);
}
