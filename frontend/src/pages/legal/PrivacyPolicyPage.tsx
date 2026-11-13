import React from 'react';

export const PrivacyPolicyPage: React.FC = () => {
  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-6">
      <h1 className="font-heading font-extrabold text-3xl sm:text-4xl text-brand-forest dark:text-white">
        Privacy Policy
      </h1>
      <p className="text-xs text-brand-text-secondary">Effective Date: November 2026</p>

      <div className="space-y-4 text-sm text-brand-text-secondary dark:text-dark-text-secondary leading-relaxed border-t border-brand-border pt-6">
        <h2 className="font-heading font-bold text-lg text-brand-forest dark:text-white">1. Information We Collect</h2>
        <p>
          BiteMint collects personal data strictly necessary to fulfill delivery orders: customer names, contact phone numbers (+91), email addresses for notifications, delivery addresses, and map coordinate locations.
        </p>

        <h2 className="font-heading font-bold text-lg text-brand-forest dark:text-white">2. Payment Security</h2>
        <p>
          Our development environment operates using a simulated payment adapter. We do not capture or store credit/debit card numbers or net-banking credentials on our servers.
        </p>

        <h2 className="font-heading font-bold text-lg text-brand-forest dark:text-white">3. Geospatial Tracking & Driver Location</h2>
        <p>
          Live GPS coordinates transmitted by delivery partners are displayed only to authorized stakeholders (the customer of that active order, the restaurant owner, and platform administrators) during active trip transit.
        </p>

        <h2 className="font-heading font-bold text-lg text-brand-forest dark:text-white">4. Account Deletion & Right to Erasure</h2>
        <p>
          Users may exercise their right to erasure at any time in Account Settings. Personal identifiers are irreversibly anonymized while retaining legally mandated audit invoices.
        </p>
      </div>
    </div>
  );
};
