p = r"D:\毕业设计\frontend\src\views\admin\AdminUserList.vue"
part = """      <el-table-column prop="email" label="邮箱" min-width="180">
        <template #default="{ row }">
          <span v-if="row.email">{{ row.email }}</span>
          <span v-else class="muted">未绑定</span>
        </template>
      </el-table-column>
      <el-table-column prop="favoriteCount" label="收藏" width="80" align="center" />
      <el-table-column label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
            {{ row.status === 1 ? '正常' : '已禁用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="createTime" label="注册时间" width="170" />
      <el-table-column label="操作" width="220" fixed="right">
        <template #default="{ row }">
          <el-button link :type="row.status === 1 ? 'warning' : 'success'" @click="toggle(row)">
            {{ row.status === 1 ? '禁用' : '启用' }}
          </el-button>
          <el-button link type="primary" @click="resetPwd(row)">重置密码</el-button>
          <el-popconfirm title="删除后不可恢复，确定删除该用户吗？" @confirm="remove(row)">
            <template #reference><el-button link type="danger">删除</el-button></template>
          </el-popconfirm>
        </template>
      </el-table-column>
    </el-table>

    <div class="pager">
      <el-pagination
        v-model:current-page="query.page"
        :page-size="query.size"
        :total="total"
        layout="prev, pager, next, total"
        background
        @current-change="load"
      />
    </div>

    <el-dialog v-model="pwdDialog.visible" title="密码已重置" width="380px" align-center>
      <p class="pwd-tip">请把下面的新密码告知用户，关闭后无法再查看：</p>
      <div class="pwd-box">{{ pwdDialog.password }}</div>
      <template #footer>
        <el-button @click="copyPwd">复制密码</el-button>
        <el-button type="primary" @click="pwdDialog.visible = false">知道了</el-button>
      </template>
    </el-dialog>
  </div>
</template>
"""
open(p, "a", encoding="utf-8", newline="").write(part)
print("part2")