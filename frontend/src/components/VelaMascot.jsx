/**
 * VELA — Futuristic Friendly Robotic Career Intelligence Assistant SVG.
 * Supports 6 expression/animation states:
 *   idle | listening | thinking | speaking | success | error
 */
export function VelaMascot({ size = 80, state = 'idle', className = '' }) {
  const isListening = state === 'listening';
  const isThinking = state === 'thinking';
  const isSpeaking = state === 'speaking';
  const isSuccess = state === 'success';
  const isError = state === 'error';

  const eyeColor = isError
    ? '#F59E0B'
    : isListening
    ? '#67E8F9'
    : isSuccess
    ? '#34D399'
    : '#22D3EE';

  const glowClass = isError
    ? 'drop-shadow-[0_4px_12px_rgba(245,158,11,0.35)]'
    : isListening || isSpeaking
    ? 'drop-shadow-[0_6px_18px_rgba(34,211,238,0.55)]'
    : 'drop-shadow-[0_6px_14px_rgba(29,99,237,0.35)]';

  return (
    <svg
      width={size}
      height={size}
      viewBox="0 0 140 140"
      fill="none"
      xmlns="http://www.w3.org/2000/svg"
      role="img"
      aria-label={`VELA robotic assistant (${state})`}
      className={`${state === 'idle' ? 'vela-float' : ''} ${glowClass} ${className}`}
    >
      <defs>
        <linearGradient id="velaHeadGrad" x1="30" y1="34" x2="110" y2="100" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#1E3A6E" />
          <stop offset="55%" stopColor="#0B1628" />
          <stop offset="100%" stopColor="#07101F" />
        </linearGradient>
        <linearGradient id="velaBodyGrad" x1="48" y1="98" x2="92" y2="128" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#2563EB" />
          <stop offset="100%" stopColor="#1D4ED8" />
        </linearGradient>
        <linearGradient id="velaVisorGrad" x1="42" y1="50" x2="98" y2="82" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stopColor="#07101F" />
          <stop offset="100%" stopColor="#0F203D" />
        </linearGradient>
      </defs>

      {/* Subtle futuristic halo */}
      <circle
        cx="70"
        cy="74"
        r="54"
        fill="#EFF6FF"
        fillOpacity="0.85"
        stroke={isListening ? '#22D3EE' : '#BFDBFE'}
        strokeWidth={isListening ? '2.5' : '1.5'}
        strokeDasharray="6 4"
      />

      {/* Antenna */}
      <line x1="70" y1="22" x2="70" y2="38" stroke="#2563EB" strokeWidth="4" strokeLinecap="round" />
      <circle
        cx="70"
        cy="17"
        r="6.5"
        fill={isError ? '#F59E0B' : '#22D3EE'}
        className={isThinking || isListening ? 'vela-pulse' : ''}
      />
      <circle cx="68" cy="15" r="2.2" fill="#FFFFFF" fillOpacity="0.9" />

      {/* Ear / sensor pods */}
      <rect x="21" y="57" width="11" height="24" rx="5.5" fill="#2563EB" />
      <rect x="108" y="57" width="11" height="24" rx="5.5" fill="#2563EB" />
      <rect x="24" y="63" width="3" height="12" rx="1.5" fill="#22D3EE" />
      <rect x="113" y="63" width="3" height="12" rx="1.5" fill="#22D3EE" />

      {/* Head shell with 3D rim */}
      <rect x="30" y="36" width="80" height="60" rx="24" fill="url(#velaHeadGrad)" stroke="#3B82F6" strokeWidth="2" />
      <path d="M44 41H96" stroke="#FFFFFF" strokeOpacity="0.22" strokeWidth="2.5" strokeLinecap="round" />

      {/* Digital Visor */}
      <rect
        x="41"
        y="49"
        width="58"
        height="34"
        rx="13"
        fill="url(#velaVisorGrad)"
        stroke={eyeColor}
        strokeOpacity="0.6"
        strokeWidth="1.8"
      />

      {/* Expressive Digital Eyes */}
      {isSuccess ? (
        <>
          <path d="M51 64C54 59 61 59 64 64" stroke={eyeColor} strokeWidth="3.2" strokeLinecap="round" />
          <path d="M76 64C79 59 86 59 89 64" stroke={eyeColor} strokeWidth="3.2" strokeLinecap="round" />
        </>
      ) : isError ? (
        <>
          <line x1="52" y1="63" x2="63" y2="63" stroke={eyeColor} strokeWidth="3" strokeLinecap="round" />
          <line x1="77" y1="63" x2="88" y2="63" stroke={eyeColor} strokeWidth="3" strokeLinecap="round" />
        </>
      ) : isThinking ? (
        <>
          <circle cx="57" cy="63" r="4.5" fill={eyeColor} className="vela-eye-scan" />
          <circle cx="83" cy="63" r="4.5" fill={eyeColor} className="vela-eye-scan" />
        </>
      ) : (
        <g className="vela-blink">
          <ellipse cx="57.5" cy="63" rx="5.2" ry={isListening ? '6.4' : '5.8'} fill={eyeColor} />
          <ellipse cx="82.5" cy="63" rx="5.2" ry={isListening ? '6.4' : '5.8'} fill={eyeColor} />
          <circle cx="59" cy="61" r="1.9" fill="#FFFFFF" />
          <circle cx="84" cy="61" r="1.9" fill="#FFFFFF" />
        </g>
      )}

      {/* Expressive Mouth / Voice Bar */}
      {isSpeaking ? (
        <rect x="61" y="73" width="18" height="4.5" rx="2.2" fill={eyeColor} className="vela-speak" />
      ) : isError ? (
        <path d="M62 76.5C65 74 75 74 78 76.5" stroke={eyeColor} strokeWidth="2.4" strokeLinecap="round" />
      ) : (
        <path d="M62 74C65 77.5 75 77.5 78 74" stroke={eyeColor} strokeWidth="2.6" strokeLinecap="round" />
      )}

      {/* Rounded Torso + Core Arc */}
      <rect x="46" y="100" width="48" height="25" rx="12.5" fill="url(#velaBodyGrad)" />
      <circle cx="70" cy="112.5" r="5.5" fill="#0B1628" />
      <circle cx="70" cy="112.5" r="3.2" fill="#22D3EE" />

      {/* Friendly Floating Hands */}
      <circle cx="36" cy="110" r="6" fill="#3B82F6" />
      <circle cx="104" cy="110" r="6" fill="#3B82F6" />
    </svg>
  );
}
