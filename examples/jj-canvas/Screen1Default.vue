<template>
  <Window :v="props.v" label="01 Daily driver">
    <CommandBar :v="props.v" />
    <div :style="{ flex: 1, display: 'flex', overflow: 'hidden', position: 'relative' }">
      <Graph :v="props.v" :selectedIdx="1" />
      <DetailPanel :v="props.v" />
      <Sketch :x="210" :y="56" text="working copy = green halo, gentle pulse" :dx="-110" :dy="30" :w="220" color="#7dd463" />
      <Sketch :x="520" :y="70" text="branches as parallel lanes — drag labels to move" :dx="-260" :dy="20" :w="260" color="#ffcc00" :flip="true" />
      <Sketch :x="820" :y="400" text="diff + actions; collapsible →" :dx="-40" :dy="-40" :w="200" :color="props.v.accent" />
    </div>
    <OpLog :v="props.v" :position="6" />
  </Window>
</template>

<script setup lang="ts">
import Window from './Window.vue'
import CommandBar from './CommandBar.vue'
import Graph from './Graph.vue'
import DetailPanel from './DetailPanel.vue'
import Sketch from './Sketch.vue'
import OpLog from './OpLog.vue'

interface Screen1DefaultProps {
  v: any
}

const props = defineProps<Screen1DefaultProps>()
</script>

<style scoped>
</style>
