p = r"D:\毕业设计\frontend\src\components\UserAuthDialog.vue"
part = """<script setup>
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
"""
open(p, "a", encoding="utf-8", newline="").write(part)
print("脚本与样式已追加")