// simple.jsx — minimal React fixture for vuemorphic smoke tests

const COLORS = { primary: '#007bff', text: '#333' };

function Button({ label, onClick, disabled }) {
  return (
    <button
      disabled={disabled}
      onClick={onClick}
      style={{ background: COLORS.primary, color: '#fff', padding: '8px 16px' }}
    >
      {label}
    </button>
  );
}

function Card({ title, children }) {
  return (
    <div style={{ border: '1px solid #ddd', padding: 16, borderRadius: 8 }}>
      <h3 style={{ color: COLORS.text }}>{title}</h3>
      {children}
    </div>
  );
}
