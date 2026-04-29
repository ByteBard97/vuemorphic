function Pill({
  changeId, desc, hash,
  state = "normal",
  width = 280,
  variant = "atelier",
  flipping = false,
  onClick,
  forceHot = false,
}) {
  const [hover, setHover] = useState(false);
  const hue = hashHue(changeId);
  const p = PILL_PRESETS[variant] || PILL_PRESETS.atelier;

  const isWorking = state === "working";
  const isConflict = state === "conflict";
  const isSelected = state === "selected";
  const isGhost = state === "ghost";
  const isRebasing = state === "rebasing";

  const hot = forceHot || hover || isSelected || isWorking;
  const sat = hot ? p.hot.sat : p.rest.sat;
  const lt  = hot ? p.hot.light : p.rest.light;

  // ---------- shared inner content ----------
  const idEl = (color) => (
    <div style={{
      fontFamily: '"JetBrains Mono", monospace',
      fontSize: 10, letterSpacing: "0.04em",
      color, fontWeight: 700, opacity: 0.95,
      lineHeight: 1.1,
    }}>{changeId}</div>
  );
  const hashEl = (color) => (
    <div style={{
      fontFamily: '"JetBrains Mono", monospace',
      fontSize: 9, color, opacity: 0.8,
      letterSpacing: "0.02em", overflow: "hidden", height: 11,
    }}>
      <span style={{
        display: "inline-block",
        transform: flipping ? "translateY(-22px)" : "translateY(0)",
        transition: "transform 200ms cubic-bezier(.2,.6,.2,1)",
      }}>
        {hash}<br/>{hash.split("").reverse().join("").slice(0,8)}
      </span>
    </div>
  );

  // ---------- shape: PILL (atelier) ----------
  if (p.shape === "pill") {
    const bg = `hsl(${hue} ${sat}% ${lt}%)`;
    const ringHue = `hsl(${hue} ${sat + 10}% ${lt + 10}%)`;
    const idColor = `hsl(${hue} ${sat - 5}% 22%)`;
    const descColor = "#0d0c0a";
    const hashColor = `hsl(${hue} ${sat - 10}% 28%)`;
    return (
      <div onClick={onClick}
        onMouseEnter={() => setHover(true)} onMouseLeave={() => setHover(false)}
        style={{
          position: "relative", width, height: p.h, borderRadius: p.radius,
          background: bg, padding: p.pad,
          opacity: isGhost ? 0.3 : 1,
          boxShadow: isWorking ? `0 0 0 3px rgba(64,166,41,0.55), 0 0 22px rgba(64,166,41,0.45)`
                    : isSelected ? `0 0 0 2px ${ringHue}`
                    : `0 1px 2px rgba(0,0,0,0.35)`,
          transition: "background 200ms, box-shadow 200ms, transform 400ms cubic-bezier(.2,.6,.2,1)",
          display: "flex", flexDirection: "column", justifyContent: "center",
          cursor: onClick ? "pointer" : "default",
        }}>
        {idEl(idColor)}
        <div style={{ fontFamily: '"Inter", sans-serif', fontSize: 13, fontWeight: p.fontWeight,
          color: descColor, lineHeight: 1.2, marginTop: 2,
          whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis", paddingRight: 38 }}>{desc}</div>
        <div style={{ position: "absolute", right: 12, bottom: 6 }}>{hashEl(hashColor)}</div>
        {isConflict && <ConflictTri />}
        {isWorking && <WorkingHalo />}
      </div>
    );
  }

  // ---------- shape: BAR (sediment) ----------
  if (p.shape === "bar") {
    const band = `hsl(${hue} ${sat}% ${lt}%)`;
    const bandHot = `hsl(${hue} ${p.hot.sat}% ${p.hot.light}%)`;
    return (
      <div onClick={onClick}
        onMouseEnter={() => setHover(true)} onMouseLeave={() => setHover(false)}
        style={{
          position: "relative", width, height: p.h, borderRadius: p.radius,
          background: hot ? "rgba(255,255,255,0.05)" : "rgba(255,255,255,0.025)",
          border: `1px solid ${hot ? "rgba(255,255,255,0.18)" : "rgba(255,255,255,0.08)"}`,
          opacity: isGhost ? 0.3 : 1,
          padding: p.pad,
          display: "flex", alignItems: "center", gap: 10,
          overflow: "hidden",
          boxShadow: isWorking ? `inset 0 0 0 1px rgba(64,166,41,0.6), 0 0 14px rgba(64,166,41,0.35)`
                    : isSelected ? `inset 0 0 0 1px ${bandHot}` : "none",
          transition: "all 200ms",
          cursor: onClick ? "pointer" : "default",
        }}>
        {/* hue band on the left */}
        <div style={{
          position: "absolute", left: 0, top: 0, bottom: 0, width: 6,
          background: hot ? bandHot : band,
          transition: "background 200ms",
        }} />
        <div style={{ flex: 1, minWidth: 0 }}>
          <div style={{ display: "flex", alignItems: "baseline", gap: 10 }}>
            <span style={{ fontFamily: '"JetBrains Mono", monospace', fontSize: 10, fontWeight: 700,
              color: hot ? bandHot : band, letterSpacing: "0.03em", flexShrink: 0 }}>{changeId}</span>
            <span style={{ fontFamily: '"JetBrains Mono", monospace', fontSize: 12, color: "#e8e6e0",
              fontWeight: p.fontWeight, whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>{desc}</span>
          </div>
        </div>
        <span style={{ fontFamily: '"JetBrains Mono", monospace', fontSize: 9, color: "#6b6a66", flexShrink: 0 }}>{hash}</span>
        {isConflict && <ConflictTri />}
      </div>
    );
  }

  // ---------- shape: LANTERN (lantern) ----------
  // charcoal chip + colored glow behind it
  const glow = `hsl(${hue} ${hot ? p.hot.sat : p.rest.sat}% ${hot ? p.hot.light : p.rest.light}%)`;
  const glowDim = `hsl(${hue} ${p.rest.sat - 10}% ${p.rest.light - 10}%)`;
  return (
    <div onClick={onClick}
      onMouseEnter={() => setHover(true)} onMouseLeave={() => setHover(false)}
      style={{
        position: "relative", width, height: p.h, borderRadius: p.radius,
        background: hot
          ? `linear-gradient(180deg, #211d18 0%, #1a1714 100%)`
          : `linear-gradient(180deg, #1a1815 0%, #131110 100%)`,
        border: `1px solid ${hot ? glow : "rgba(255,220,180,0.08)"}`,
        opacity: isGhost ? 0.32 : 1,
        padding: p.pad,
        display: "flex", flexDirection: "column", justifyContent: "center",
        boxShadow: isWorking
          ? `0 0 0 2px rgba(64,166,41,0.55), 0 0 28px ${glow}, inset 0 0 0 1px rgba(64,166,41,0.4)`
          : hot
          ? `0 0 32px ${glow}cc, 0 0 0 1px ${glow}66, 0 1px 2px rgba(0,0,0,0.5)`
          : `0 0 14px ${glowDim}66, 0 1px 2px rgba(0,0,0,0.5)`,
        transition: "all 220ms cubic-bezier(.2,.6,.2,1)",
        cursor: onClick ? "pointer" : "default",
      }}>
      {/* hue lantern dot */}
      <div style={{
        position: "absolute", left: 12, top: 12, width: 10, height: 10, borderRadius: "50%",
        background: glow,
        boxShadow: `0 0 10px ${glow}, 0 0 4px ${glow}`,
        transition: "all 200ms",
      }} />
      <div style={{ paddingLeft: 20 }}>
        <div style={{ fontFamily: '"JetBrains Mono", monospace', fontSize: 10.5, color: glow,
          letterSpacing: "0.06em", fontWeight: 700, lineHeight: 1.1, transition: "color 200ms" }}>{changeId}</div>
        <div style={{ fontFamily: '"Inter", sans-serif', fontSize: 13, fontWeight: p.fontWeight,
          color: hot ? "#fff8eb" : "#e8dfd0", lineHeight: 1.25, marginTop: 3,
          whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis", paddingRight: 44,
          transition: "color 200ms" }}>{desc}</div>
      </div>
      <div style={{ position: "absolute", right: 12, bottom: 7,
        fontFamily: '"JetBrains Mono", monospace', fontSize: 9, color: "#7a6c5a", opacity: 0.85,
        letterSpacing: "0.02em" }}>{hash}</div>
      {isConflict && <ConflictTri />}
      {isWorking && <WorkingHalo />}
    </div>
  );
}
