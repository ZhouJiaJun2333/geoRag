<script setup lang="ts">
import { ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()
const route = useRoute()

const mode = ref<'login' | 'register'>('login')
const username = ref('')
const password = ref('')
const email = ref('')
const loading = ref(false)
const error = ref('')

async function submit() {
  error.value = ''
  loading.value = true
  try {
    if (mode.value === 'login') {
      await auth.login(username.value, password.value)
    } else {
      await auth.register(username.value, password.value, email.value || undefined)
    }
    const redirect = (route.query.redirect as string) || '/chat'
    router.replace(redirect)
  } catch (e: any) {
    error.value = e.response?.data?.detail || e.message || '请求失败'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="flex h-full items-center justify-center bg-claude-bg">
    <div class="card w-[380px] p-8">
      <div class="mb-6 flex items-center gap-3">
        <div class="h-8 w-8 rounded-full bg-claude-accent" />
        <h1 class="font-serif text-2xl font-semibold">GeoRag</h1>
      </div>
      <h2 class="mb-4 text-lg font-medium">
        {{ mode === 'login' ? '登录' : '注册' }}
      </h2>
      <form class="flex flex-col gap-3" @submit.prevent="submit">
        <div>
          <label class="mb-1 block text-xs text-claude-muted">用户名</label>
          <input v-model="username" class="input" autocomplete="username" required />
        </div>
        <div v-if="mode === 'register'">
          <label class="mb-1 block text-xs text-claude-muted">邮箱 (可选)</label>
          <input v-model="email" type="email" class="input" autocomplete="email" />
        </div>
        <div>
          <label class="mb-1 block text-xs text-claude-muted">密码</label>
          <input
            v-model="password"
            type="password"
            class="input"
            :autocomplete="mode === 'login' ? 'current-password' : 'new-password'"
            required
          />
        </div>
        <p v-if="error" class="text-sm text-red-600">{{ error }}</p>
        <button class="btn-primary mt-2" :disabled="loading">
          {{ loading ? '请稍候…' : mode === 'login' ? '登录' : '注册并登录' }}
        </button>
      </form>
      <div class="mt-4 text-center text-sm text-claude-muted">
        <button
          class="hover:text-claude-accent"
          @click="mode = mode === 'login' ? 'register' : 'login'"
        >
          {{ mode === 'login' ? '没有账号？去注册' : '已有账号？去登录' }}
        </button>
      </div>
    </div>
  </div>
</template>
