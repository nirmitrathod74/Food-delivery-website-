import React from 'react';

export const TermsConditionsPage: React.FC = () => {
  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-6">
      <h1 className="font-heading font-extrabold text-3xl sm:text-4xl text-brand-forest dark:text-white">
        Terms and Conditions
      </h1>
      <p className="text-xs text-brand-text-secondary">Effective Date: November 2026</p>

      <div className="space-y-4 text-sm text-brand-text-secondary dark:text-dark-text-secondary leading-relaxed border-t border-brand-border pt-6">
        <h2 className="font-heading font-bold text-lg text-brand-forest dark:text-white">1. Platform Services</h2>
        <p>
          BiteMint operates an online multi-restaurant food ordering and delivery marketplace connecting customers with verified restaurant kitchens and independent delivery partners.
        </p>

        <h2 className="font-heading font-bold text-lg text-brand-forest dark:text-white">2. Single-Restaurant Cart Rule</h2>
        <p>
          Each active cart and subsequent order is restricted to exactly one restaurant partner. If items from an alternate kitchen are added, the customer will be prompted to replace the previous cart.
        </p>

        <h2 className="font-heading font-bold text-lg text-brand-forest dark:text-white">3. Delivery & Verification OTP</h2>
        <p>
          Delivery completion requires sharing the secret 4-digit verification code generated in the order tracking screen with the delivery rider upon physical package arrival.
        </p>
      </div>
    </div>
  );
};
