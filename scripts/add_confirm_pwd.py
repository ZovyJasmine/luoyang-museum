p = r"D:\毕业设计\frontend\src\components\UserAuthDialog.vue"
s = open(p, encoding="utf-8").read()

# 1) 模板：密码框后面加确认密码
old = """      <el-form-item>
        <el-input v-model="form.password" type="password" show-password placeholder="密码（至少 6 位）" size="large" @keyup.enter="submit">
          <template #prefix><el-icon><Lock /></el-icon></template>
        </el-input>
      </el-form-item>"""
new = """      <el-form-item>
        <el-input v-model="form.password" type="password" show-password placeholder="密码（至少 6 位）" size="large" @keyup.enter="submit">
          <template #prefix><el-icon><Lock /></el-icon></template>
        </el-input>
      </el-form-item>
      <el-form-item v-if="mode === 'register'">
        <el-input v-model="form.confirmPassword" type="password" show-password placeholder="确认密码（再输入一次）" size="large" @keyup.enter="submit">
          <template #prefix><el-icon><Lock /></el-icon></template>
        </el-input>
      </el-form-item>"""
assert old in s
s = s.replace(old, new, 1)

# 2) form 增加字段
s = s.replace("const form = reactive({ username: '', password: '', nickname: '' })",
              "const form = reactive({ username: '', password: '', confirmPassword: '', nickname: '' })", 1)

# 3) 注册时校验两次一致
old2 = """  if (mode.value === 'register' && username.length < 3) return ElMessage.warning('用户名至少 3 位')"""
new2 = """  if (mode.value === 'register' && username.length < 3) return ElMessage.warning('用户名至少 3 位')
  if (mode.value === 'register' && form.password !== form.confirmPassword) {
    return ElMessage.warning('两次输入的密码不一致')
  }"""
assert old2 in s
s = s.replace(old2, new2, 1)

# 4) 成功后清空两个密码
s = s.replace("    form.password = ''\n  } catch (e) {", "    form.password = ''\n    form.confirmPassword = ''\n  } catch (e) {", 1)

open(p, "w", encoding="utf-8", newline="").write(s)
print("已加确认密码")