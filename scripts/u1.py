p = r"D:\毕业设计\frontend\src\views\admin\AdminUserList.vue"
part = """<template>
  <div class="page">
    <div class="toolbar">
      <el-input v-model="query.keyword" placeholder="搜索用户名 / 昵称 / 邮箱" clearable class="kw"
                @keyup.enter="reload" @clear="reload">
        <template #prefix><el-icon><Search /></el-icon></template>
      </el-input>
      <el-button type="primary" @click="reload">查询</el-button>
      <div class="spacer"></div>
      <span class="hint">共 {{ total }} 位注册用户</span>
    </div>

    <el-table v-loading="loading" :data="rows" stripe style="width: 100%">
      <el-table-column prop="id" label="ID" width="70" />
      <el-table-column prop="username" label="用户名" min-width="130" />
      <el-table-column prop="nickname" label="昵称" min-width="120" />
"""
open(p, "w", encoding="utf-8", newline="").write(part)
print("part1")