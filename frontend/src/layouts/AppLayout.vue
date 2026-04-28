<script setup lang="ts">
import { onMounted } from 'vue'
import { RouterLink, RouterView, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const router = useRouter()

onMounted(async () => {
  if (auth.token && !auth.user) {
    try {
      await auth.fetchMe()
    } catch {
      auth.logout()
      router.replace('/login')
    }
  }
})

function handleLogout() {
  auth.logout()
  router.replace('/login')
}

const navItems = [
  { to: '/chat', label: '对话', icon: 'chat' },
  { to: '/kb', label: '知识库', icon: 'kb' },
  { to: '/settings', label: '设置', icon: 'settings' },
]
</script>

<template>
  <div class="flex h-full">
    <aside
      class="flex w-14 shrink-0 flex-col items-center gap-2 border-r border-claude-border bg-claude-panel py-3"
    >
      <div
        class="mb-1 flex h-8 w-8 items-center justify-center rounded-full bg-claude-accent text-xs font-semibold text-white"
      >
        Gr
      </div>
      <RouterLink
        v-for="item in navItems"
        :key="item.to"
        :to="item.to"
        :title="item.label"
        class="group flex h-10 w-10 items-center justify-center rounded-xl text-claude-muted transition-colors hover:bg-claude-border/60 hover:text-claude-ink"
        active-class="bg-claude-border/80 text-claude-ink"
      >
        <!-- chat -->
        <svg v-if="item.icon === 'chat'" class="h-[18px] w-[18px]" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15a2 2 0 0 1-2 2H8l-5 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>
        <!-- kb -->
        <svg v-else-if="item.icon === 'kb'" class="h-[18px] w-[18px]" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>
        <!-- settings -->
        <svg v-else class="h-[18px] w-[18px]" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg>
      </RouterLink>
      <div class="flex-1" />
      <button
        :title="auth.user?.username ?? '退出'"
        class="flex h-10 w-10 items-center justify-center rounded-full bg-claude-border/60 text-sm font-semibold text-claude-ink hover:bg-claude-border"
        @click="handleLogout"
      >
        {{ (auth.user?.username ?? '?').slice(0, 1).toUpperCase() }}
      </button>
    </aside>
    <main class="flex-1 overflow-hidden">
      <RouterView />
    </main>
  </div>
</template>
