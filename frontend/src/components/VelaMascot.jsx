/**
 * Original friendly blue robot mascot for VELA (rule-based state-machine assistant).
 * Full interactive right-side panel arrives in Phase 10.
 */
export function VelaMascot({ size = 120, className = '' }) {
  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 140 140"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      role="img"
      aria-label="VELA, the friendly blue rule-based career guide robot"
      className={className}
    >
      {/* Subtle cyan aura */}
      <circle cx="70" cy="74" r="56" fill="#EFF6FF" />
      <circle cx="70" cy="74" r="46" stroke="#DBEAFE" strokeWidth="2" strokeDasharray="5 5" />

      {/* Antenna */}
      <line x1="70" y1="22" x2="70" y2="38" stroke="#1D63ED" strokeWidth="4" strokeLinecap="round" />
      <circle cx="70" cy="18" r="6" fill="#22D3EE" />
      <circle cx="68.2" cy="16.2" r="2" fill="#FFFFFF" fillOpacity="0.85" />

      {/* Side ear pods */}
      <rect x="22" y="58" width="11" height="22" rx="5.5" fill="#1D63ED" />
      <rect x="107" y="58" width="11" height="22" rx="5.5" fill="#1D63ED" />

      {/* Head shell */}
      <rect x="30" y="38" width="80" height="58" rx="22" fill="#0B1628" />
      <rect x="34" y="42" width="72" height="50" rx="18" fill="#12233D" />

      {/* Visor screen */}
      <rect x="42" y="50" width="56" height="32" rx="12" fill="#07101F" stroke="#1D63ED" strokeWidth="2" />

      {/* Friendly glowing eyes */}
      <ellipse cx="58" cy="64" rx="5" ry="6" fill="#22D3EE" />
      <ellipse cx="82" cy="64" rx="5" ry="6" fill="#22D3EE" />
      <circle cx="59.5" cy="62" r="1.8" fill="#FFFFFF" />
      <circle cx="83.5" cy="62" r="1.8" fill="#FFFFFF" />

      {/* Smile */}
      <path
        d="M62 74.5C64.5 77.5 75.5 77.5 78 74.5"
        stroke="#22D3EE"
        strokeWidth="2.6"
        strokeLinecap="round"
      />

      {/* Torso */}
      <rect x="48" y="99" width="44" height="24" rx="12" fill="#1D63ED" />
      <circle cx="70" cy="111" r="5" fill="#22D3EE" />
      <circle cx="70" cy="111" r="2.2" fill="#FFFFFF" />

      {/* Little floating hands */}
      <circle cx="38" cy="109" r="6" fill="#2563EB" />
      <circle cx="102" cy="109" r="6" fill="#2563EB" />
    </svg>
  );
}
