p = r"D:\毕业设计\backend\src\main\resources\mapper\SysUserMapper.xml"
xml = """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE mapper PUBLIC "-//mybatis.org//DTD Mapper 3.0//EN"
        "http://mybatis.org/dtd/mybatis-3-mapper.dtd">
<mapper namespace="com.luoyang.museum.mapper.SysUserMapper">

    <!-- 后台用户列表：收藏数用子查询，数据量小无需 join 分组 -->
    <select id="selectAdminUserPage" resultType="com.luoyang.museum.vo.AdminUserVO">
        SELECT u.id, u.username, u.nickname, u.email, u.status, u.create_time,
               (SELECT COUNT(*) FROM user_favorite f WHERE f.user_id = u.id) AS favorite_count
        FROM sys_user u
        <where>
            <if test="keyword != null and keyword != ''">
                AND (u.username LIKE CONCAT('%', #{keyword}, '%')
                  OR u.nickname LIKE CONCAT('%', #{keyword}, '%')
                  OR u.email LIKE CONCAT('%', #{keyword}, '%'))
            </if>
        </where>
        ORDER BY u.id DESC
    </select>

</mapper>
"""
open(p, "w", encoding="utf-8", newline="").write(xml)
print("SysUserMapper.xml 已生成")