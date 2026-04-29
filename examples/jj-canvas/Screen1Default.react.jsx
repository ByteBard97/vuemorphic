function Screen1Default({ v }) {
  return (
    <Window v={v} label="01 Daily driver">
      <CommandBar v={v} />
      <div style={{ flex: 1, display: "flex", overflow: "hidden", position: "relative" }}>
        <Graph v={v} selectedIdx={1} />
        <DetailPanel v={v} />
        <Sketch x={210} y={56} text="working copy = green halo, gentle pulse" dx={-110} dy={30} w={220} color="#7dd463" />
        <Sketch x={520} y={70} text="branches as parallel lanes — drag labels to move" dx={-260} dy={20} w={260} color="#ffcc00" flip />
        <Sketch x={820} y={400} text="diff + actions; collapsible →" dx={-40} dy={-40} w={200} color={v.accent} />
      </div>
      <OpLog v={v} position={6} />
    </Window>
  );
}
