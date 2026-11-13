import React, { useState, useEffect } from 'react';
import { Cookie, Check, X, Settings2 } from 'lucide-react';
import axiosClient from '../../api/axiosClient';

export const CookieBanner: React.FC = () => {
  const [visible, setVisible] = useState(false);
  const [customize, setCustomize] = useState(false);
  const [functional, setFunctional] = useState(false);
  const [analytics, setAnalytics] = useState(false);
  const [marketing, setMarketing] = useState(false);

  useEffect(() => {
    const saved = localStorage.getItem('bitemint_cookie_consent');
    if (!saved) {
      setVisible(true);
    }
  }, []);

  const saveConsent = async (f: boolean, a: boolean, m: boolean) => {
    const consentObj = {
      necessary: true,
      functional: f,
      analytics: a,
      marketing: m,
      timestamp: new Date().toISOString(),
    };
    localStorage.setItem('bitemint_cookie_consent', JSON.stringify(consentObj));
    setVisible(false);

    try {
      await axiosClient.post('/legal/cookie-consent/', {
        necessary: true,
        functional: f,
        analytics: a,
        marketing: m,
      });
    } catch {
      // Offline fallback silent
    }
  };

  if (!visible) return null;

  return (
    <div className="fixed bottom-4 left-4 right-4 md:left-8 md:max-w-lg z-50 rounded-3xl bg-white/95 dark:bg-dark-card/95 backdrop-blur-md border border-brand-border dark:border-dark-border p-6 shadow-elevated animate-slideUp">
      <div className="flex items-start gap-3">
        <div className="w-10 h-10 rounded-2xl bg-brand-mint text-brand-green-dark flex items-center justify-center flex-shrink-0">
          <Cookie className="w-5 h-5" />
        </div>
        <div>
          <h4 className="font-heading font-bold text-base text-brand-forest dark:text-brand-mint">
            Cookie & Privacy Preferences
          </h4>
          <p className="text-xs text-brand-text-secondary dark:text-dark-text-secondary mt-1 leading-relaxed">
            We use essential cookies to power our food delivery platform. Optional cookies help us understand customer satisfaction and deliver relevant promotions.
          </p>
        </div>
      </div>

      {customize && (
        <div className="mt-4 pt-4 border-t border-brand-border dark:border-dark-border space-y-3">
          <label className="flex items-center justify-between text-xs font-medium cursor-not-allowed opacity-75">
            <span>Essential Operations (Required)</span>
            <input type="checkbox" checked disabled className="rounded text-brand-green" />
          </label>
          <label className="flex items-center justify-between text-xs font-medium cursor-pointer">
            <span>Functional Preferences</span>
            <input
              type="checkbox"
              checked={functional}
              onChange={(e) => setFunctional(e.target.checked)}
              className="rounded text-brand-green focus:ring-brand-green"
            />
          </label>
          <label className="flex items-center justify-between text-xs font-medium cursor-pointer">
            <span>Anonymous Analytics</span>
            <input
              type="checkbox"
              checked={analytics}
              onChange={(e) => setAnalytics(e.target.checked)}
              className="rounded text-brand-green focus:ring-brand-green"
            />
          </label>
          <label className="flex items-center justify-between text-xs font-medium cursor-pointer">
            <span>Promotional Offers</span>
            <input
              type="checkbox"
              checked={marketing}
              onChange={(e) => setMarketing(e.target.checked)}
              className="rounded text-brand-green focus:ring-brand-green"
            />
          </label>
        </div>
      )}

      <div className="mt-5 flex flex-wrap items-center justify-end gap-2">
        {!customize ? (
          <>
            <button
              onClick={() => setCustomize(true)}
              className="py-2 px-3 text-xs font-semibold text-brand-text-secondary hover:text-brand-forest dark:hover:text-white transition-colors"
            >
              Customize
            </button>
            <button
              onClick={() => saveConsent(false, false, false)}
              className="py-2 px-3 rounded-xl border border-brand-border text-xs font-semibold text-brand-text-secondary hover:bg-brand-bg transition-colors"
            >
              Reject Optional
            </button>
            <button
              onClick={() => saveConsent(true, true, true)}
              className="py-2 px-4 rounded-xl bg-brand-green hover:bg-brand-green-dark text-brand-forest text-xs font-bold shadow-soft transition-all"
            >
              Accept All
            </button>
          </>
        ) : (
          <button
            onClick={() => saveConsent(functional, analytics, marketing)}
            className="py-2 px-5 rounded-xl bg-brand-green hover:bg-brand-green-dark text-brand-forest text-xs font-bold shadow-soft transition-all"
          >
            Save Choices
          </button>
        )}
      </div>
    </div>
  );
};
