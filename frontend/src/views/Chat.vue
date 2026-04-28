<script setup lang="ts">
import { computed, defineAsyncComponent, nextTick, onMounted, ref, watch } from 'vue'
import ConversationList from '@/components/chat/ConversationList.vue'
import Composer from '@/components/chat/Composer.vue'
import { useChatStore } from '@/stores/chat'
import { useSettingsStore } from '@/stores/settings'
import { listKBs, type KnowledgeBase } from '@/api/kb'

const chat = useChatStore()
const settings = useSettingsStore()
const MessageBubble = defineAsyncComponent(() => import('@/components/chat/MessageBubble.vue'))

const scroller = ref<HTMLDivElement | null>(null)
const kbs = ref<KnowledgeBase[]>([])
const kbPickerOpen = ref(false)

const empty = computed(() => chat.messages.length === 0 && !chat.streaming)
const selectedKbLabel = computed(() => {
  if (!settings.state.rag_enabled) return 'RAG 关闭'
  const ids = settings.state.kb_ids || []
  if (!ids.length) return '未选知识库'
  if (ids.length === 1) {
    const kb = kbs.value.find((k) => k.id === ids[0])
    return kb ? kb.name : `KB #${ids[0]}`
  }
  return `${ids.length} 个知识库`
})

async function scrollToBottom() {
  await nextTick()
  const el = scroller.value
  if (!el) return
  el.scrollTo({ top: el.scrollHeight, behavior: 'smooth' })
}

watch(
  () => chat.messages.map((m) => m.content.length).join('|'),
  () => scrollToBottom(),
)
watch(
  () => chat.activeId,
  () => scrollToBottom(),
)

onMounted(async () => {
  await Promise.all([chat.loadList(), settings.loadModels()])
  try {
    kbs.value = await listKBs()
  } catch {
    kbs.value = []
  }
})

function toggleKb(id: number) {
  const set = new Set(settings.state.kb_ids || [])
  if (set.has(id)) set.delete(id)
  else set.add(id)
  settings.state.kb_ids = Array.from(set)
}

function onSubmit(text: string) {
  chat.send(text)
}
</script>

<template>
  <div class="flex h-full">
    <ConversationList />

    <section class="flex h-full flex-1 flex-col bg-claude-bg">
      <header
        class="flex h-12 shrink-0 items-center gap-3 border-b border-claude-border bg-claude-bg/80 px-6 text-sm backdrop-blur"
      >
        <span class="truncate font-medium">
          {{ chat.active?.title ?? '新对话' }}
        </span>
        <span class="text-claude-muted">·</span>
        <select
          v-model="settings.state.model"
          class="rounded-md border border-claude-border bg-white px-2 py-0.5 text-xs text-claude-ink focus:border-claude-accent focus:outline-none"
        >
          <option v-if="!settings.models.length" :value="settings.state.model">
            {{ settings.state.model || '未加载模型' }}
          </option>
          <option v-for="m in settings.models" :key="m.name" :value="m.name">
            {{ m.name }}
          </option>
        </select>

        <!-- RAG toggle + KB picker -->
        <label
          class="flex cursor-pointer items-center gap-1.5 rounded-md border border-claude-border bg-white px-2 py-0.5 text-xs"
          :class="settings.state.rag_enabled ? 'text-claude-accent' : 'text-claude-muted'"
        >
          <input
            v-model="settings.state.rag_enabled"
            type="checkbox"
            class="accent-claude-accent"
          />
          RAG
        </label>

        <!-- Thinking toggle: disables hidden reasoning trace for qwen3 / deepseek-r1 etc.
             Off by default because thinking delays the first visible token. -->
        <label
          class="flex cursor-pointer items-center gap-1.5 rounded-md border border-claude-border bg-white px-2 py-0.5 text-xs"
          :class="settings.state.think ? 'text-claude-accent' : 'text-claude-muted'"
          title="关闭可让模型直接输出答案，跳过隐藏思考阶段（qwen3 / deepseek-r1 等）"
        >
          <input
            v-model="settings.state.think"
            type="checkbox"
            class="accent-claude-accent"
          />
          思考
        </label>

        <div class="relative">
          <button
            class="rounded-md border border-claude-border bg-white px-2 py-0.5 text-xs hover:border-claude-accent"
            :class="settings.state.rag_enabled ? 'text-claude-ink' : 'text-claude-muted'"
            :disabled="!settings.state.rag_enabled"
            @click="kbPickerOpen = !kbPickerOpen"
          >
            📚 {{ selectedKbLabel }} ▾
          </button>
          <!-- Backdrop to close -->
          <div
            v-if="kbPickerOpen"
            class="fixed inset-0 z-20"
            @click="kbPickerOpen = false"
          />
          <div
            v-if="kbPickerOpen"
            class="absolute left-0 top-full z-30 mt-1 min-w-[220px] rounded-md border border-claude-border bg-white py-1 shadow-soft"
          >
            <div
              v-if="!kbs.length"
              class="px-3 py-2 text-xs text-claude-muted"
            >
              还没有知识库
            </div>
            <label
              v-for="kb in kbs"
              :key="kb.id"
              class="flex cursor-pointer items-center gap-2 px-3 py-1.5 text-xs hover:bg-claude-bg"
            >
              <input
                type="checkbox"
                :checked="(settings.state.kb_ids || []).includes(kb.id)"
                class="accent-claude-accent"
                @change="toggleKb(kb.id)"
              />
              <span class="flex-1 truncate">{{ kb.name }}</span>
              <span class="text-claude-muted">{{ kb.chunk_count }} 块</span>
            </label>
          </div>
        </div>

        <div class="ml-auto text-xs text-claude-muted">
          temp {{ settings.state.temperature.toFixed(2) }}
        </div>
      </header>

      <div ref="scroller" class="flex-1 overflow-y-auto">
        <div v-if="empty" class="flex h-full items-center justify-center">
          <div class="text-center">
            <h1 class="font-serif text-4xl text-claude-ink">你好</h1>
            <p class="mt-2 text-sm text-claude-muted">问点什么吧。</p>
          </div>
        </div>
        <div v-else class="mx-auto flex w-full max-w-3xl flex-col gap-5 px-4 py-8">
          <MessageBubble
            v-for="m in chat.messages"
            :key="m.id"
            :msg="m"
            @regenerate="chat.regenerateResponse"
          />
        </div>
      </div>

      <Composer :streaming="chat.streaming" @submit="onSubmit" @stop="chat.stopStreaming()" />
    </section>
  </div>
</template>
