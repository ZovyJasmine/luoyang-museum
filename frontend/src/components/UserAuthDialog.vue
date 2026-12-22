<template>
  <el-dialog
    :model-value="modelValue"
    :title="title"
    width="380px"
    align-center
    @update:model-value="$emit('update:modelValue', $event)"
  >
    <template v-if="mode !== 'forgot'">
      <el-form :model="form" @submit.prevent="submit">
        <el-form-item>
          <el-input v-model="form.username" placeholder="用户名（3-20 位字母/数字/下划线）" size="large">
            <template #prefix><el-icon><User /></el-icon></template>
          </el-input>
        </el-form-item>
        <el-form-item v-if="mode === 'register'">
          <el-input v-model="form.nickname" placeholder="昵称（选填）" size="large">
            <template #prefix><el-icon><Avatar /></el-icon></template>
          </el-input>
        </el-form-item>
        <el-form-item v-if="mode === 'register'">
          <el-input v-model="form.email" placeholder="邮箱（选填，用于找回密码）" size="large">
            <template #prefix><el-icon><Message /></el-icon></template>
          </el-input>
        </el-form-item>
        <el-form-item>
          <el-input v-model="form.password" type="password" show-password placeholder="密码（至少 6 位）" size="large" @keyup.enter="submit">
            <template #prefix><el-icon><Lock /></el-icon></template>
          </el-input>
        </el-form-item>
        <el-form-item v-if="mode === 'register'">
          <el-input v-model="form.confirmPassword" type="password" show-password placeholder="确认密码（再输入一次）" size="large" @keyup.enter="submit">
            <template #prefix><el-icon><Lock /></el-icon></template>
          </el-input>
        </el-form-item>
      </el-form>

      <el-button type="primary" size="large" class="submit" :loading="busy" @click="submit">
        {{ mode === 'login' ? '登 录' : '注 册' }}
      </el-button>

      <div class="switch">
        <template v-if="mode === 'login'">
          还没有账号？<a @click="switchMode('register')">立即注册</a>
          <span class="sep">·</span>
          <a @click="switchMode('forgot')">忘记密码？</a>
        </template>
        <template v-else>
          已有账号？<a @click="switchMode('login')">直接登录</a>
        </template>
      </div>
    </template>

    <template v-else>
      <el-form :model="form" @submit.prevent="codeSent ? doReset() : doSendCode()">
        <el-form-item>
          <el-input v-model="form.username" placeholder="注册时使用的用户名" size="large" :disabled="codeSent">
            <template #prefix><el-icon><User /></el-icon></template>
          </el-input>
        </el-form-item>
        <el-form-item v-if="codeSent">
          <el-input v-model="form.code" placeholder="6 位验证码" size="large" maxlength="6">
            <template #prefix><el-icon><Message /></el-icon></template>
          </el-input>
        </el-form-item>
        <el-form-item v-if="codeSent">
          <el-input v-model="form.newPassword" type="password" show-password placeholder="新密码（至少 6 位）" size="large">
            <template #prefix><el-icon><Lock /></el-icon></template>
          </el-input>
        </el-form-item>
      </el-form>

      <div v-if="codeSent" class="hint">验证码已发送至 {{ maskedEmail }}，10 分钟内有效，没收到请检查垃圾邮件</div>

      <el-button type="primary" size="large" class="submit" :loading="busy" @click="codeSent ? doReset() : doSendCode()">
        {{ codeSent ? '重置密码' : '发送验证码' }}
      </el-button>

      <div class="switch"><a @click="switchMode('login')">← 返回登录</a></div>
    </template>
  </el-dialog>
</template>

<script setup>
import { computed, reactive, ref, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { resetPassword, sendResetCode, userLogin, userRegister } from '@/api'
import { userStore } from '@/stores/user'

const props = defineProps({ modelValue: Boolean, defaultMode: { type: String, default: 'login' } })
const emit = defineEmits(['update:modelValue', 'success'])

const mode = ref(props.defaultMode)
const busy = ref(false)
const codeSent = ref(false)
const maskedEmail = ref('')
const form = reactive({
  username: '', password: '', confirmPassword: '', nickname: '', email: '',
  code: '', newPassword: ''
})

const title = computed(() => {
  if (mode.value === 'login') return '登录'
  if (mode.value === 'register') return '注册'
  return '找回密码'
})

watch(() => props.modelValue, (v) => {
  if (v) {
    mode.value = props.defaultMode
    codeSent.value = false
  }
})
watch(() => props.defaultMode, (v) => { mode.value = v })

function switchMode(m) {
  mode.value = m
  form.password = ''
  form.confirmPassword = ''
  form.code = ''
  form.newPassword = ''
  codeSent.value = false
}

async function submit() {
  const username = form.username.trim()
  if (!username || !form.password) return ElMessage.warning('请填写用户名和密码')
  if (mode.value === 'register' && username.length < 3) return ElMessage.warning('用户名至少 3 位')
  if (mode.value === 'register' && form.password !== form.confirmPassword) {
    return ElMessage.warning('两次输入的密码不一致')
  }

  busy.value = true
  try {
    const data = mode.value === 'login'
      ? await userLogin({ username, password: form.password })
      : await userRegister({
          username,
          password: form.password,
          nickname: form.nickname.trim() || undefined,
          email: form.email.trim() || undefined
        })
    userStore.login(data)
    ElMessage.success(mode.value === 'login' ? '登录成功' : '注册成功，已自动登录')
    emit('success', data)
    emit('update:modelValue', false)
    form.password = ''
    form.confirmPassword = ''
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  } finally {
    busy.value = false
  }
}

async function doSendCode() {
  const username = form.username.trim()
  if (!username) return ElMessage.warning('请输入用户名')

  busy.value = true
  try {
    const data = await sendResetCode(username)
    maskedEmail.value = data.email
    codeSent.value = true
    ElMessage.success('验证码已发送')
  } catch (e) {
    ElMessage.error(e.message || '发送失败')
  } finally {
    busy.value = false
  }
}

async function doReset() {
  if (!form.code.trim()) return ElMessage.warning('请输入验证码')
  if (!form.newPassword || form.newPassword.length < 6) return ElMessage.warning('新密码至少 6 位')

  busy.value = true
  try {
    await resetPassword({
      username: form.username.trim(),
      code: form.code.trim(),
      newPassword: form.newPassword
    })
    ElMessage.success('密码已重置，请用新密码登录')
    switchMode('login')
  } catch (e) {
    ElMessage.error(e.message || '重置失败')
  } finally {
    busy.value = false
  }
}
</script>

<style scoped>
.submit { width: 100%; letter-spacing: 6px; }
.switch { text-align: center; font-size: 12.5px; color: var(--ly-muted); margin-top: 14px; }
.switch a { color: var(--ly-red); cursor: pointer; margin-left: 2px; }
.switch a:hover { text-decoration: underline; }
.sep { margin: 0 8px; color: #d9d0c2; }
.hint { font-size: 12px; color: #8a6a3a; background: #faf5ea; border-radius: 6px; padding: 8px 10px; margin-bottom: 12px; line-height: 1.6; }
</style>
