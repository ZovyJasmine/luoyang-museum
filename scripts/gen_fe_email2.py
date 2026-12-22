p = r"D:\毕业设计\frontend\src\components\UserAuthDialog.vue"
part = """<template>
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

"""
open(p, "w", encoding="utf-8", newline="").write(part)
print("模板已写入")