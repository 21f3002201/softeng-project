<template>
  <aside
    class="w-full md:w-64 md:min-h-screen bg-white/80 backdrop-blur border-b md:border-b-0 md:border-r border-gray-200"
  >
    <div class="flex items-center gap-3 px-6 py-5">
      <div class="w-10 h-10 rounded-lg bg-indigo-600 flex items-center justify-center text-white font-bold">
        R
      </div>
      <div class="leading-tight">
        <div class="text-base font-semibold text-gray-900">RestroOps</div>
        <div class="text-xs text-gray-500">{{ roleLabel }}</div>
      </div>
    </div>

    <nav class="px-3 pb-4">
      <ul class="flex md:flex-col gap-1 overflow-x-auto md:overflow-x-visible">
        <li v-for="section in sections" :key="section.id" class="shrink-0">
          <button
            type="button"
            class="w-full flex items-center gap-2 px-3 py-2 rounded-lg text-sm font-medium transition"
            :class="
              activeSectionId === section.id
                ? 'bg-indigo-50 text-indigo-700'
                : 'text-gray-700 hover:bg-gray-50'
            "
            @click="$emit('select', section.id)"
          >
            <span class="whitespace-nowrap">{{ section.label }}</span>
          </button>
        </li>
      </ul>
    </nav>
  </aside>
</template>

<script setup lang="ts">
type AdminSection = {
  id: string
  label: string
}

const props = withDefaults(
  defineProps<{
  sections: AdminSection[]
  activeSectionId: string
  roleLabel?: string
}>(),
  {
    roleLabel: 'Admin'
  }
)

const roleLabel = props.roleLabel

defineEmits<{
  (e: 'select', sectionId: string): void
}>()
</script>
