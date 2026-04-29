<template>
  <div v-if="stateConfig" :style="stateStyle">
    {{ stateConfig.l }}
  </div>
</template>

<script setup lang="ts">
import { computed, type CSSProperties } from 'vue'
import { WF } from '@/registries/WF'

interface StatePillProps {
  state: any
}

const props = defineProps<StatePillProps>()

const stateConfig = computed(() => {
  const m = {
    idle:    { c: WF.inkDim, l: "● IDLE · pre-flight" },
    running: { c: WF.green,  l: "● RUNNING · t+00:42" },
    paused:  { c: WF.yellow, l: "● PAUSED · t+00:27" },
  }
  return m[props.state as keyof typeof m]
})

const stateStyle = computed((): CSSProperties => ({
  padding: "4px 10px",
  border: `1.5px dashed ${stateConfig.value?.c}`,
  borderRadius: "20px",
  background: "rgba(19,25,32,0.8)",
  color: stateConfig.value?.c,
  fontFamily: "'Kalam', cursive",
  fontSize: "12px",
  letterSpacing: "0.5px",
}))
</script>

<style scoped>
</style>
