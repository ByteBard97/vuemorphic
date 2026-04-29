function StatePill({ state }) {
  const m = {
    idle:    { c: WF.inkDim, l: "● IDLE · pre-flight" },
    running: { c: WF.green,  l: "● RUNNING · t+00:42" },
    paused:  { c: WF.yellow, l: "● PAUSED · t+00:27" },
  }[state];
  return (
    <div style={{
      padding: "4px 10px",
      border: `1.5px dashed ${m.c}`,
      borderRadius: 20,
      background: "rgba(19,25,32,0.8)",
      color: m.c,
      fontFamily: "'Kalam', cursive",
      fontSize: 12,
      letterSpacing: 0.5,
    }}>
      {m.l}
    </div>
  );
}
