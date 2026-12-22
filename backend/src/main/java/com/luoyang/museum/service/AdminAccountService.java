package com.luoyang.museum.service;

import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.dto.AdminAccountSaveDTO;
import com.luoyang.museum.vo.AdminAccountVO;

public interface AdminAccountService {

    PageResult<AdminAccountVO> page(int page, int size, String keyword);

    Long create(AdminAccountSaveDTO dto);

    void update(Long id, AdminAccountSaveDTO dto);

    /** 返回新的随机密码明文，由操作人转告 */
    String resetPassword(Long id);

    void delete(Long id);
}
