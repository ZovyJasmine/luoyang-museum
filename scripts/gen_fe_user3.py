p = r"D:\毕业设计\frontend\src\components\SiteHeader.vue"
s = open(p, encoding="utf-8").read()

# 1) 模板：nav 里加用户区
old_nav_end = """        <router-link to="/admin" class="nav-link admin">后台管理</router-link>
      </nav>"""
new_nav_end = """        <router-link to="/admin" class="nav-link admin">后台管理</router-link>

        <div class="user-area">
          <el-dropdown v-if="userStore.token" @command="onCommand">
            <span class="user-btn">
              <el-icon><User /></el-icon> {{ userStore.nickname }}
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="fav">我的收藏</el-dropdown-item>
                <el-dropdown-item command="logout" divided>退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
          <a v-else class="login-link" @click="authVisible = true">登录 / 注册</a>
        </div>
      </nav>

      <UserAuthDialog v-model="authVisible" />"""
assert old_nav_end in s
s = s.replace(old_nav_end, new_nav_end, 1)

# 2) script
old_script = "<script setup>\n</script>"
new_script = """<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import UserAuthDialog from './UserAuthDialog.vue'
import { userStore } from '@/stores/user'

const router = useRouter()
const authVisible = ref(false)

function onCommand(cmd) {
  if (cmd === 'fav') router.push('/favorites')
  if (cmd === 'logout') {
    userStore.logout()
    ElMessage.success('已退出登录')
  }
}
</script>"""
assert old_script in s
s = s.replace(old_script, new_script, 1)

# 3) 样式
old_css = ".nav-link.admin { opacity: .7; font-size: 13px; margin-left: 8px; border-left: 1px solid rgba(255,255,255,.25); border-radius: 0 6px 6px 0; }"
new_css = """.nav-link.admin { opacity: .7; font-size: 13px; margin-left: 8px; border-left: 1px solid rgba(255,255,255,.25); border-radius: 0 6px 6px 0; }

.user-area { display: flex; align-items: center; margin-left: 10px; padding-left: 12px; border-left: 1px solid rgba(255,255,255,.25); }
.user-btn { display: flex; align-items: center; gap: 5px; font-size: 13.5px; color: #fff; cursor: pointer; opacity: .92; }
.user-btn:hover { opacity: 1; }
.login-link { font-size: 13.5px; color: #fff; opacity: .92; cursor: pointer; padding: 6px 10px; border-radius: 6px; }
.login-link:hover { opacity: 1; background: rgba(255,255,255,.12); }"""
assert old_css in s
s = s.replace(old_css, new_css, 1)

open(p, "w", encoding="utf-8", newline="").write(s)
print("SiteHeader 已加用户区")