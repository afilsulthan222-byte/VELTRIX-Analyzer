import { createContext, useContext, useState } from 'react';
import { VelaFloatingButton, VelaPanel } from '../components/VelaPanel';

const VelaContext = createContext(null);

export function VelaProvider({ children }) {
  const [open, setOpen] = useState(false);

  return (
    <VelaContext.Provider
      value={{
        open,
        openVela: () => setOpen(true),
        closeVela: () => setOpen(false),
        toggleVela: () => setOpen((v) => !v),
      }}
    >
      {children}
      {!open && <VelaFloatingButton onClick={() => setOpen(true)} />}
      <VelaPanel open={open} onClose={() => setOpen(false)} />
    </VelaContext.Provider>
  );
}

export function useVela() {
  const ctx = useContext(VelaContext);
  if (!ctx) throw new Error('useVela must be used inside VelaProvider');
  return ctx;
}
