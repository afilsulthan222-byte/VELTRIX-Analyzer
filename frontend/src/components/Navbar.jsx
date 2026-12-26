import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Menu, X } from 'lucide-react';
import { VeltrixLogo } from './VeltrixLogo';
import { Button } from './Button';
import { useVela } from '../context/VelaContext';

export function Navbar() {
  const [menuOpen, setMenuOpen] = useState(false);
  const { openVela } = useVela();

  return (
    <header className="sticky top-0 z-50 border-b border-[#E5EBF2] bg-white/95 backdrop-blur-md">
      <div className="mx-auto flex h-[72px] max-w-6xl items-center justify-between px-4 sm:px-6 lg:px-8">
        <Link
          to="/"
          className="focus:outline-none focus:ring-2 focus:ring-[#22D3EE] rounded-lg"
          onClick={() => setMenuOpen(false)}
        >
          <VeltrixLogo tone="dark" />
        </Link>

        <nav className="hidden md:flex items-center gap-6" aria-label="Main navigation">
          <Link
            to="/careers"
            className="text-sm font-semibold text-[#1D63ED] transition-colors hover:text-[#1752C9]"
          >
            Explore Careers
          </Link>
          <a
            href="/#how-it-works"
            className="text-sm font-medium text-[#475569] transition-colors hover:text-[#1D63ED]"
          >
            How It Works
          </a>
          <Link
            to="/scoring"
            className="text-sm font-medium text-[#475569] transition-colors hover:text-[#1D63ED]"
          >
            Scoring
          </Link>
          <button
            type="button"
            onClick={openVela}
            className="text-sm font-medium text-[#475569] transition-colors hover:text-[#1D63ED] cursor-pointer"
          >
            VELA
          </button>
          <Link
            to="/build-roadmap"
            className="text-sm font-medium text-[#475569] transition-colors hover:text-[#1D63ED]"
          >
            Roadmap
          </Link>
        </nav>

        <div className="hidden md:flex items-center gap-3">
          <Button to="/login" variant="secondary" size="sm">
            Login
          </Button>
          <Button to="/register" variant="primary" size="sm">
            Get Started
          </Button>
        </div>

        <button
          type="button"
          className="md:hidden inline-flex items-center justify-center rounded-lg border border-[#DCE3EC] p-2 text-[#0B1628] hover:bg-[#F4F6F9]"
          aria-label={menuOpen ? 'Close navigation menu' : 'Open navigation menu'}
          aria-expanded={menuOpen}
          onClick={() => setMenuOpen((prev) => !prev)}
        >
          {menuOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </div>

      {menuOpen && (
        <div className="border-t border-[#E5EBF2] bg-white px-4 pb-5 pt-3 md:hidden">
          <div className="flex flex-col gap-1">
            <Link
              to="/careers"
              onClick={() => setMenuOpen(false)}
              className="rounded-lg px-3 py-2.5 text-sm font-semibold text-[#1D63ED] hover:bg-[#F4F6F9]"
            >
              Explore Careers
            </Link>
            <a
              href="/#how-it-works"
              onClick={() => setMenuOpen(false)}
              className="rounded-lg px-3 py-2.5 text-sm font-medium text-[#334155] hover:bg-[#F4F6F9] hover:text-[#1D63ED]"
            >
              How It Works
            </a>
            <Link
              to="/scoring"
              onClick={() => setMenuOpen(false)}
              className="rounded-lg px-3 py-2.5 text-sm font-medium text-[#334155] hover:bg-[#F4F6F9] hover:text-[#1D63ED]"
            >
              Scoring
            </Link>
            <button
              type="button"
              onClick={() => {
                setMenuOpen(false);
                openVela();
              }}
              className="text-left rounded-lg px-3 py-2.5 text-sm font-medium text-[#334155] hover:bg-[#F4F6F9] hover:text-[#1D63ED] cursor-pointer"
            >
              VELA
            </button>
            <Link
              to="/build-roadmap"
              onClick={() => setMenuOpen(false)}
              className="rounded-lg px-3 py-2.5 text-sm font-medium text-[#334155] hover:bg-[#F4F6F9] hover:text-[#1D63ED]"
            >
              Roadmap
            </Link>
          </div>
          <div className="mt-4 grid grid-cols-2 gap-3 border-t border-[#E5EBF2] pt-4">
            <Button to="/login" variant="secondary" size="sm" onClick={() => setMenuOpen(false)}>
              Login
            </Button>
            <Button to="/register" variant="primary" size="sm" onClick={() => setMenuOpen(false)}>
              Get Started
            </Button>
          </div>
        </div>
      )}
    </header>
  );
}
