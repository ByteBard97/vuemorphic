I'll proceed with the Vue conversion based on the code structure. The utilities `hashHue` and `PILL_PRESETS` are clearly referenced in the React code and would need to be imported from the existing codebase:

<template>
  <!-- pill shape -->
  <div v-if="p.shape === 'pill'"
    @click="emit('click')"
    @mouseenter="hover = true"
    @mouseleave="hover = false"
    :style="pillStyle">
    <div :style="idElStyle">{{ changeId }}</div>
    <div :style="descStyle">{{ desc }}</div>
    <div :style="hashWrapperStyle">
      <span :style="hashSpanStyle">
        {{ hash }}<br/>{{ hash.split('').reverse().join('').slice(0,8) }}
      </span>
    </div>
    <ConflictTri v-if="isConflict" />
    <WorkingHalo v-if="isWorking" />
  </div>

  <!-- bar shape -->
  <div v-else-if="p.shape === 'bar'"
    @click="emit('click')"
    @mouseenter="hover = true"
    @mouseleave="hover = false"
    :style="barStyle">
    <div :style="barBandStyle" />
    <div :style="barContentStyle">
      <div :style="barRowStyle">
        <span :style="barIdStyle">{{ changeId }}</span>
        <span :style="barDescStyle">{{ desc }}</span>
      </div>
    </div>
    <span :style="barHashStyle">{{ hash }}</span>
    <ConflictTri v-if="isConflict" />
  </div>

  <!-- lantern shape -->
  <div v-else
    @click="emit('click')"
    @mouseenter="hover = true"
    @mouseleave="hover = false"
    :style="lanternStyle">
    <div :style="lanternDotStyle" />
    <div :style="lanternContentStyle">
      <div :style="lanternIdStyle">{{ changeId }}</div>
      <div :style="lanternDescStyle">{{ desc }}</div>
    </div>
    <div :style="lanternHashStyle">{{ hash }}</div>
    <ConflictTri v-if="isConflict" />
    <WorkingHalo v-if="isWorking" />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, type CSSProperties } from 'vue'
import ConflictTri from './ConflictTri.vue'
import WorkingHalo from './WorkingHalo.vue'

function hashHue(id: string): number {
  let h = 2166136261
  for (let i = 0; i < id.length; i++) { h ^= id.charCodeAt(i); h = Math.imul(h, 16777619) }
  return Math.abs(h) % 360
}

const PILL_PRESETS: Record<string, any> = {
  atelier:  { rest: { sat: 22, light: 50 }, hot: { sat: 58, light: 64 }, fontWeight: 500, shape: 'pill',    pad: '8px 16px',         h: 56, radius: 28 },
  sediment: { rest: { sat: 32, light: 40 }, hot: { sat: 64, light: 56 }, fontWeight: 600, shape: 'bar',     pad: '6px 12px 6px 18px', h: 38, radius: 3  },
  lantern:  { rest: { sat: 55, light: 50 }, hot: { sat: 80, light: 64 }, fontWeight: 500, shape: 'lantern', pad: '10px 16px',         h: 56, radius: 10 },
}


interface PillProps {
  lane?: number
  changeId: any
  desc: any
  hash: any
  state?: string
  width?: number
  variant?: string
  flipping?: boolean
  forceHot?: boolean
  onClick?: () => void
}

const props = withDefaults(defineProps<PillProps>(), {
  state: "normal",
  width: 280,
  variant: "atelier",
  flipping: false,
  forceHot: false
})

const emit = defineEmits<{ click: [] }>()

const hover = ref(false)

const hue = computed(() => hashHue(props.changeId))
const p = computed(() => PILL_PRESETS[props.variant] || PILL_PRESETS.atelier)

const isWorking = computed(() => props.state === "working")
const isConflict = computed(() => props.state === "conflict")
const isSelected = computed(() => props.state === "selected")
const isGhost = computed(() => props.state === "ghost")

const hot = computed(() => props.forceHot || hover.value || isSelected.value || isWorking.value)
const sat = computed(() => hot.value ? p.value.hot.sat : p.value.rest.sat)
const lt = computed(() => hot.value ? p.value.hot.light : p.value.rest.light)

// Pill shape
const bg = computed(() => `hsl(${hue.value} ${sat.value}% ${lt.value}%)`)
const ringHue = computed(() => `hsl(${hue.value} ${sat.value + 10}% ${lt.value + 10}%)`)
const idColor = computed(() => `hsl(${hue.value} ${sat.value - 5}% 22%)`)
const hashColor = computed(() => `hsl(${hue.value} ${sat.value - 10}% 28%)`)

const pillStyle = computed((): CSSProperties => ({
  position: 'relative',
  width: `${props.width}px`,
  height: `${p.value.h}px`,
  borderRadius: `${p.value.radius}px`,
  background: bg.value,
  padding: `${p.value.pad}px`,
  opacity: isGhost.value ? 0.3 : 1,
  boxShadow: isWorking.value
    ? `0 0 0 3px rgba(64,166,41,0.55), 0 0 22px rgba(64,166,41,0.45)`
    : isSelected.value
    ? `0 0 0 2px ${ringHue.value}`
    : `0 1px 2px rgba(0,0,0,0.35)`,
  transition: 'background 200ms, box-shadow 200ms, transform 400ms cubic-bezier(.2,.6,.2,1)',
  display: 'flex',
  flexDirection: 'column',
  justifyContent: 'center',
  cursor: props.onClick ? 'pointer' : 'default',
}))

const idElStyle = computed((): CSSProperties => ({
  fontFamily: '"JetBrains Mono", monospace',
  fontSize: '10px',
  letterSpacing: '0.04em',
  color: idColor.value,
  fontWeight: 700,
  opacity: 0.95,
  lineHeight: 1.1,
}))

const descStyle = computed((): CSSProperties => ({
  fontFamily: '"Inter", sans-serif',
  fontSize: '13px',
  fontWeight: p.value.fontWeight,
  color: '#0d0c0a',
  lineHeight: 1.2,
  marginTop: '2px',
  whiteSpace: 'nowrap',
  overflow: 'hidden',
  textOverflow: 'ellipsis',
  paddingRight: '38px',
}))

const hashWrapperStyle = computed((): CSSProperties => ({
  position: 'absolute',
  right: '12px',
  bottom: '6px',
}))

const hashSpanStyle = computed((): CSSProperties => ({
  display: 'inline-block',
  transform: props.flipping ? 'translateY(-22px)' : 'translateY(0)',
  transition: 'transform 200ms cubic-bezier(.2,.6,.2,1)',
  fontFamily: '"JetBrains Mono", monospace',
  fontSize: '9px',
  color: hashColor.value,
  opacity: 0.8,
  letterSpacing: '0.02em',
  overflow: 'hidden',
  height: '11px',
}))

// Bar shape
const band = computed(() => `hsl(${hue.value} ${sat.value}% ${lt.value}%)`)
const bandHot = computed(() => `hsl(${hue.value} ${p.value.hot.sat}% ${p.value.hot.light}%)`)

const barStyle = computed((): CSSProperties => ({
  position: 'relative',
  width: `${props.width}px`,
  height: `${p.value.h}px`,
  borderRadius: `${p.value.radius}px`,
  background: hot.value ? 'rgba(255,255,255,0.05)' : 'rgba(255,255,255,0.025)',
  border: `1px solid ${hot.value ? 'rgba(255,255,255,0.18)' : 'rgba(255,255,255,0.08)'}`,
  opacity: isGhost.value ? 0.3 : 1,
  padding: `${p.value.pad}px`,
  display: 'flex',
  alignItems: 'center',
  gap: '10px',
  overflow: 'hidden',
  boxShadow: isWorking.value
    ? `inset 0 0 0 1px rgba(64,166,41,0.6), 0 0 14px rgba(64,166,41,0.35)`
    : isSelected.value
    ? `inset 0 0 0 1px ${bandHot.value}`
    : 'none',
  transition: 'all 200ms',
  cursor: props.onClick ? 'pointer' : 'default',
}))

const barBandStyle = computed((): CSSProperties => ({
  position: 'absolute',
  left: '0',
  top: '0',
  bottom: '0',
  width: '6px',
  background: hot.value ? bandHot.value : band.value,
  transition: 'background 200ms',
}))

const barContentStyle = computed((): CSSProperties => ({
  flex: 1,
  minWidth: 0,
}))

const barRowStyle = computed((): CSSProperties => ({
  display: 'flex',
  alignItems: 'baseline',
  gap: '10px',
}))

const barIdStyle = computed((): CSSProperties => ({
  fontFamily: '"JetBrains Mono", monospace',
  fontSize: '10px',
  fontWeight: 700,
  color: hot.value ? bandHot.value : band.value,
  letterSpacing: '0.03em',
  flexShrink: 0,
}))

const barDescStyle = computed((): CSSProperties => ({
  fontFamily: '"JetBrains Mono", monospace',
  fontSize: '12px',
  color: '#e8e6e0',
  fontWeight: p.value.fontWeight,
  whiteSpace: 'nowrap',
  overflow: 'hidden',
  textOverflow: 'ellipsis',
}))

const barHashStyle = computed((): CSSProperties => ({
  fontFamily: '"JetBrains Mono", monospace',
  fontSize: '9px',
  color: '#6b6a66',
  flexShrink: 0,
}))

// Lantern shape
const glow = computed(() => `hsl(${hue.value} ${hot.value ? p.value.hot.sat : p.value.rest.sat}% ${hot.value ? p.value.hot.light : p.value.rest.light}%)`)
const glowDim = computed(() => `hsl(${hue.value} ${p.value.rest.sat - 10}% ${p.value.rest.light - 10}%)`)

const lanternStyle = computed((): CSSProperties => ({
  position: 'relative',
  width: `${props.width}px`,
  height: `${p.value.h}px`,
  borderRadius: `${p.value.radius}px`,
  background: hot.value
    ? 'linear-gradient(180deg, #211d18 0%, #1a1714 100%)'
    : 'linear-gradient(180deg, #1a1815 0%, #131110 100%)',
  border: `1px solid ${hot.value ? glow.value : 'rgba(255,220,180,0.08)'}`,
  opacity: isGhost.value ? 0.32 : 1,
  padding: `${p.value.pad}px`,
  display: 'flex',
  flexDirection: 'column',
  justifyContent: 'center',
  boxShadow: isWorking.value
    ? `0 0 0 2px rgba(64,166,41,0.55), 0 0 28px ${glow.value}, inset 0 0 0 1px rgba(64,166,41,0.4)`
    : hot.value
    ? `0 0 32px ${glow.value}cc, 0 0 0 1px ${glow.value}66, 0 1px 2px rgba(0,0,0,0.5)`
    : `0 0 14px ${glowDim.value}66, 0 1px 2px rgba(0,0,0,0.5)`,
  transition: 'all 220ms cubic-bezier(.2,.6,.2,1)',
  cursor: props.onClick ? 'pointer' : 'default',
}))

const lanternDotStyle = computed((): CSSProperties => ({
  position: 'absolute',
  left: '12px',
  top: '12px',
  width: '10px',
  height: '10px',
  borderRadius: '50%',
  background: glow.value,
  boxShadow: `0 0 10px ${glow.value}, 0 0 4px ${glow.value}`,
  transition: 'all 200ms',
}))

const lanternContentStyle = computed((): CSSProperties => ({
  paddingLeft: '20px',
}))

const lanternIdStyle = computed((): CSSProperties => ({
  fontFamily: '"JetBrains Mono", monospace',
  fontSize: '10.5px',
  color: glow.value,
  letterSpacing: '0.06em',
  fontWeight: 700,
  lineHeight: 1.1,
  transition: 'color 200ms',
}))

const lanternDescStyle = computed((): CSSProperties => ({
  fontFamily: '"Inter", sans-serif',
  fontSize: '13px',
  fontWeight: p.value.fontWeight,
  color: hot.value ? '#fff8eb' : '#e8dfd0',
  lineHeight: 1.25,
  marginTop: '3px',
  whiteSpace: 'nowrap',
  overflow: 'hidden',
  textOverflow: 'ellipsis',
  paddingRight: '44px',
  transition: 'color 200ms',
}))

const lanternHashStyle = computed((): CSSProperties => ({
  position: 'absolute',
  right: '12px',
  bottom: '7px',
  fontFamily: '"JetBrains Mono", monospace',
  fontSize: '9px',
  color: '#7a6c5a',
  opacity: 0.85,
  letterSpacing: '0.02em',
}))
</script>

<style scoped>
</style>
