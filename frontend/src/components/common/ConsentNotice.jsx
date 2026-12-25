import React, { useState, useEffect } from 'react';
import { ShieldCheck } from 'lucide-react';
import { BRAND_NAME } from '../../config/brand';

export default function ConsentNotice() {
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    try {
      const saved = localStorage.getItem('tiffin_user_consent');
      if (!saved) setVisible(true);
    } catch {
      // ignore
    }
  }, []);

  const accept = () => {
    try {
      localStorage.setItem(
        'tiffin_user_consent',
        JSON.stringify({ necessary: true, accepted_at: new Date().toISOString() })
      );
    } catch {
      // ignore
    }
    setVisible(false);
  };

  if (!visible) return null;

  return (
    <div
      role="region"
      aria-label="Storage and privacy consent notice"
      className="fixed bottom-20 md:bottom-6 left-4 right-4 md:left-6 md:right-auto md:max-w-md z-50 rounded-sm bg-white border border-[#E9E5DF] p-4 shadow-lg flex flex-col gap-3 text-xs text-[#263746]"
    >
      <div className="flex items-start gap-2.5">
        <ShieldCheck size={18} strokeWidth={2} className="text-[#3B73A5] shrink-0 mt-0.5" />
        <p className="text-[#667786] leading-relaxed">
          <strong className="text-[#263746] font-semibold">{BRAND_NAME}</strong> uses essential browser storage to secure your session and preserve your cart items.
        </p>
      </div>

      <div className="flex justify-end gap-2">
        <button
          type="button"
          onClick={accept}
          className="px-3.5 py-1.5 rounded-sm bg-[#3B73A5] hover:bg-[#2C5880] text-white text-xs font-semibold transition-colors cursor-pointer"
        >
          Got it
        </button>
      </div>
    </div>
  );
}
