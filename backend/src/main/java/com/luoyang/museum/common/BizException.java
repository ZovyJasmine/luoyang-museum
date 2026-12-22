package com.luoyang.museum.common;

/**
 * 业务异常。
 * 业务层的"可预期错误"（如文物不存在、分类下还有文物）统一抛这个异常，
 * 由全局异常处理器转成 Result 返回，避免每个方法都写 try-catch。
 */
public class BizException extends RuntimeException {

    private final int code;

    public BizException(String message) {
        this(400, message);
    }

    public BizException(int code, String message) {
        super(message);
        this.code = code;
    }

    public int getCode() {
        return code;
    }
}
