import React from 'react';

export const CookiePolicyPage: React.FC = () => {
  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-6">
      <h1 className="font-heading font-extrabold text-3xl sm:text-4xl text-brand-forest dark:text-white">
        Cookie Policy
      </h1>
      <p className="text-xs text-brand-text-secondary">Effective Date: November 2026</p>

      <div className="space-y-4 text-sm text-brand-text-secondary dark:text-dark-text-secondary leading-relaxed border-t border-brand-border pt-6">
        <h2 className="font-heading font-bold text-lg text-brand-forest dark:text-white">1. Necessary Cookies</h2>
        <p>
          Essential cookies store session tokens and authentication states required for account security, cart persistence, and checkout previews.
        </p>

        <h2 className="font-heading font-bold text-lg text-brand-forest dark:text-white">2. Optional Functional & Analytics Cookies</h2>
        <p>
          Optional cookies remember your theme choices and provide anonymous site interaction statistics. These cookies are never loaded without explicit customer consent.
        </p>
      </div>
    </div>
  );
};
