import { Link } from 'react-router-dom';

const VARIANTS = {
  primary:
    'bg-[#1D63ED] text-white hover:bg-[#1752C9] shadow-sm border border-transparent',
  secondary:
    'bg-white text-[#0B1628] border border-[#DCE3EC] hover:border-[#1D63ED] hover:text-[#1D63ED]',
  ghostLight:
    'bg-white/10 text-white border border-white/20 hover:bg-white/15',
  dark:
    'bg-[#0B1628] text-white hover:bg-[#12233D] border border-transparent',
};

const SIZES = {
  sm: 'px-3.5 py-2 text-sm rounded-lg',
  md: 'px-5 py-2.5 text-sm rounded-xl',
  lg: 'px-6 py-3 text-[15px] rounded-xl',
};

export function Button({
  children,
  to,
  href,
  variant = 'primary',
  size = 'md',
  className = '',
  ...props
}) {
  const classes = `inline-flex items-center justify-center gap-2 font-semibold whitespace-nowrap transition-all duration-150 cursor-pointer focus:outline-none focus:ring-2 focus:ring-[#22D3EE] focus:ring-offset-2 ${VARIANTS[variant] || VARIANTS.primary} ${SIZES[size] || SIZES.md} ${className}`;

  if (to) {
    return (
      <Link to={to} className={classes} {...props}>
        {children}
      </Link>
    );
  }

  if (href) {
    return (
      <a href={href} className={classes} {...props}>
        {children}
      </a>
    );
  }

  return (
    <button type="button" className={classes} {...props}>
      {children}
    </button>
  );
}
