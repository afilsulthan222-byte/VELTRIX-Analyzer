/**
 * Original geometric VELTRIX brand mark (two interlocking vector planes forming a V)
 * paired with the single-line wordmark.
 */
export function VeltrixLogo({ tone = 'dark', className = '' }) {
  const isLight = tone === 'light';

  return (
    <span
      className={`inline-flex items-center gap-2.5 whitespace-nowrap shrink-0 select-none ${className}`}
    >
      <svg
        width="30"
        height="30"
        viewBox="0 0 32 32"
        fill="none"
        xmlns="http://www.w3.org/2000/svg"
        aria-hidden="true"
        className="shrink-0"
      >
        <rect
          width="32"
          height="32"
          rx="8"
          fill={isLight ? '#12233D' : '#0B1628'}
        />
        <path d="M7.5 9L14.2 23.5H17.4L10.7 9H7.5Z" fill="#1D63ED" />
        <path d="M24.5 9L17.8 23.5H14.6L21.3 9H24.5Z" fill="#22D3EE" />
        <path
          d="M16 14.5L19.1 9H12.9L16 14.5Z"
          fill="#FFFFFF"
          fillOpacity="0.92"
        />
      </svg>
      <span
        className={`text-[18px] font-extrabold tracking-[0.06em] leading-none font-[var(--font-display)] ${
          isLight ? 'text-white' : 'text-[#0B1628]'
        }`}
      >
        VELTRIX
      </span>
    </span>
  );
}
