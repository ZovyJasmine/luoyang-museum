package com.luoyang.museum.service;

import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.entity.SysAuditLog;

public interface AuditService {

    /** 记录一条操作日志；内部吞掉异常，绝不能影响业务本身 */
    void log(String module, String action, String target, String detail);

    /** 指定操作人记录日志：用于登录这类鉴权前发生的动作 */
    void logAs(Long operatorId, String operatorName, String role, String src,
               String module, String action, String target, String detail);

    /** 日志分页查询 */
    PageResult<SysAuditLog> page(int page, int size, String module, String keyword, String start, String end);

    /** 概览：今日操作数、总条数 */
    java.util.Map<String, Object> overview();
}
