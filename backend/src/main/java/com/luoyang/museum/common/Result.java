package com.luoyang.museum.common;

import io.swagger.v3.oas.annotations.media.Schema;
import lombok.Data;

/**
 * 统一返回结构。
 * 设计目的：前端只需判断 code 是否为 200，不用记 HTTP 状态码与业务错误的对应关系。
 */
@Data
@Schema(description = "统一返回结果")
public class Result<T> {

    @Schema(description = "业务状态码，200 表示成功")
    private int code;

    @Schema(description = "提示信息，出错时前端可直接展示")
    private String msg;

    @Schema(description = "业务数据")
    private T data;

    private Result(int code, String msg, T data) {
        this.code = code;
        this.msg = msg;
        this.data = data;
    }

    public static <T> Result<T> ok(T data) {
        return new Result<>(200, "success", data);
    }

    public static Result<Void> ok() {
        return new Result<>(200, "success", null);
    }

    public static <T> Result<T> fail(int code, String msg) {
        return new Result<>(code, msg, null);
    }
}
