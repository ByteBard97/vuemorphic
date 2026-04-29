<template>
  <TweakRow :label="props.label">
    <div
      ref="trackRef"
      role="radiogroup"
      :class="dragging ? 'twk-seg dragging' : 'twk-seg'"
      @pointerdown="onPointerDown"
    >
      <div
        class="twk-seg-thumb"
        :style="{
          left: `calc(2px + ${idx} * (100% - 4px) / ${opts.length})`,
          width: `calc((100% - 4px) / ${opts.length})`,
        }"
      />
      <button
        v-for="o in opts"
        :key="o.value"
        type="button"
        role="radio"
        :aria-checked="o.value === props.value"
      >
        {{ o.label }}
      </button>
    </div>
  </TweakRow>
</template>

<script setup lang="ts">
import { computed, ref } from 'vue'
import TweakRow from './TweakRow.vue'

interface Option { value: any; label: string }

interface TweakRadioProps {
  label: string
  value: any
  options: (string | Option)[]
  onChange?: (v: any) => void
}

const props = defineProps<TweakRadioProps>()
const emit = defineEmits<{ change: [value: any] }>()

const trackRef = ref<HTMLDivElement | null>(null)
const dragging = ref(false)

const opts = computed<Option[]>(() =>
  props.options.map((o) =>
    typeof o === 'object' ? o : { value: o, label: String(o) }
  )
)

const idx = computed(() => {
  const i = opts.value.findIndex((o) => o.value === props.value)
  return Math.max(0, i)
})

const valueRef = ref(props.value)

function segAt(clientX: number): any {
  const el = trackRef.value
  if (!el) return props.value
  const r = el.getBoundingClientRect()
  const inner = r.width - 4
  const n = opts.value.length
  const i = Math.floor(((clientX - r.left - 2) / inner) * n)
  return opts.value[Math.max(0, Math.min(n - 1, i))].value
}

function onPointerDown(e: PointerEvent) {
  dragging.value = true
  valueRef.value = props.value
  const v0 = segAt(e.clientX)
  if (v0 !== valueRef.value) {
    props.onChange?.(v0)
    emit('change', v0)
  }
  const move = (ev: PointerEvent) => {
    if (!trackRef.value) return
    const v = segAt(ev.clientX)
    if (v !== valueRef.value) {
      valueRef.value = v
      props.onChange?.(v)
      emit('change', v)
    }
  }
  const up = () => {
    dragging.value = false
    window.removeEventListener('pointermove', move)
    window.removeEventListener('pointerup', up)
  }
  window.addEventListener('pointermove', move)
  window.addEventListener('pointerup', up)
}
</script>

<style scoped>
</style>
