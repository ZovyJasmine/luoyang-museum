package com.luoyang.museum.service.impl;

import com.baomidou.mybatisplus.core.toolkit.Wrappers;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import com.luoyang.museum.common.PageResult;
import com.luoyang.museum.entity.SysAuditLog;
import com.luoyang.museum.mapper.SysAuditLogMapper;
import com.luoyang.museum.service.AuditService;
import com.luoyang.museum.util.CurrentAdmin;
import jakarta.servlet.http.HttpServletRequest;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;
import org.springframework.web.context.request.RequestAttributes;
import org.springframework.web.context.request.RequestContextHolder;
import org.springframework.web.context.request.ServletRequestAttributes;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.LinkedHashMap;
import java.util.Map;

@Slf4j
@Service
@RequiredArgsConstructor
public class AuditServiceImpl implements AuditService {

    private final SysAuditLogMapper logMapper;
    private final CurrentAdmin currentAdmin;

    @Override
    public void log(String module, String action, String target, String detail) {
        try {
            SysAuditLog item = new SysAuditLog();
            item.setOperatorId(currentAdmin.id());
            item.setOperatorName(currentAdmin.name());
            item.setOperatorRole(currentAdmin.role());
            item.setOperatorSrc(currentAdmin.src());
            item.setModule(module);
            item.setAction(action);
            item.setTarget(cut(target, 160));
            item.setDetail(cut(detail, 500));
            item.setIp(clientIp());
            item.setCreateTime(LocalDateTime.now());
            logMapper.insert(item);
        } catch (Exception e) {
            // 审计日志失败不能影响正常业务，只在控制台留下痕迹
            log.warn("写审计日志失败: {}", e.getMessage());
        }
    }

    @Override
    public void logAs(Long operatorId, String operatorName, String role, String src,
                      String module, String action, String target, String detail) {
        try {
            SysAuditLog item = new SysAuditLog();
            item.setOperatorId(operatorId);
            item.setOperatorName(operatorName);
            item.setOperatorRole(role);
            item.setOperatorSrc(src);
            item.setModule(module);
            item.setAction(action);
            item.setTarget(cut(target, 160));
            item.setDetail(cut(detail, 500));
            item.setIp(clientIp());
            item.setCreateTime(LocalDateTime.now());
            logMapper.insert(item);
        } catch (Exception e) {
            log.warn("写审计日志失败: {}", e.getMessage());
        }
    }

    @Override
    public PageResult<SysAuditLog> page(int page, int size, String module, String keyword, String start, String end) {
        Page<SysAuditLog> mpPage = new Page<>(Math.max(1, page), Math.min(100, Math.max(1, size)));
        var q = Wrappers.<SysAuditLog>lambdaQuery();
        if (module != null && !module.isBlank()) {
            q.eq(SysAuditLog::getModule, module.trim());
        }
        if (keyword != null && !keyword.isBlank()) {
            String kw = keyword.trim();
            q.and(w -> w.like(SysAuditLog::getOperatorName, kw)
                    .or().like(SysAuditLog::getTarget, kw)
                    .or().like(SysAuditLog::getDetail, kw)
                    .or().like(SysAuditLog::getAction, kw));
        }
        if (start != null && !start.isBlank()) {
            q.ge(SysAuditLog::getCreateTime, LocalDate.parse(start).atStartOfDay());
        }
        if (end != null && !end.isBlank()) {
            q.lt(SysAuditLog::getCreateTime, LocalDate.parse(end).plusDays(1).atStartOfDay());
        }
        q.orderByDesc(SysAuditLog::getId);
        return PageResult.of(logMapper.selectPage(mpPage, q));
    }

    @Override
    public Map<String, Object> overview() {
        Map<String, Object> out = new LinkedHashMap<>();
        out.put("total", logMapper.selectCount(null));
        out.put("today", logMapper.selectCount(Wrappers.<SysAuditLog>lambdaQuery()
                .ge(SysAuditLog::getCreateTime, LocalDate.now().atStartOfDay())));
        return out;
    }

    private String clientIp() {
        RequestAttributes ra = RequestContextHolder.getRequestAttributes();
        if (!(ra instanceof ServletRequestAttributes sra)) {
            return null;
        }
        HttpServletRequest req = sra.getRequest();
        // 经过 Nginx 等反向代理时真实 IP 在 X-Forwarded-For 的第一段
        String xff = req.getHeader("X-Forwarded-For");
        if (xff != null && !xff.isBlank()) {
            int comma = xff.indexOf(',');
            return (comma > 0 ? xff.substring(0, comma) : xff).trim();
        }
        return req.getRemoteAddr();
    }

    private static String cut(String s, int max) {
        if (s == null) {
            return null;
        }
        return s.length() <= max ? s : s.substring(0, max);
    }
}
