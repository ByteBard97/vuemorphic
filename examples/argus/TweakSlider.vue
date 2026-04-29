<template>
  <TweakRow :label="label" :value="`${value}${unit}`">
    <input 
      type="range" 
      class="twk-slider" 
      :min="min" 
      :max="max" 
      :step="step"
      :value="value" 
      @change="(e) => emit('change', Number((e.target as HTMLInputElement).value))"
    />
  </TweakRow>
</template>

<script setup lang="ts">
import TweakRow from './TweakRow.vue'

interface TweakSliderProps {
  label: string
  value: number
  min?: number
  max?: number
  step?: number
  unit?: string
}

const props = withDefaults(defineProps<TweakSliderProps>(), { min: 0, max: 100, step: 1, unit: '' })

const emit = defineEmits<{ change: [value: number] }>()
</script>

<style scoped>
</style>
