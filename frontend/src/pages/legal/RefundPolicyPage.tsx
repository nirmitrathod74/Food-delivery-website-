import React from 'react';

export const RefundPolicyPage: React.FC = () => {
  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-6">
      <h1 className="font-heading font-extrabold text-3xl sm:text-4xl text-brand-forest dark:text-white">
        Refund & Cancellation Policy
      </h1>
      <p className="text-xs text-brand-text-secondary">Effective Date: November 2026</p>

      <div className="space-y-4 text-sm text-brand-text-secondary dark:text-dark-text-secondary leading-relaxed border-t border-brand-border pt-6">
        <h2 className="font-heading font-bold text-lg text-brand-forest dark:text-white">1. Order Cancellation Rules</h2>
        <p>
          Customers may cancel their order free of charge while in the <code>PLACED</code> or <code>ACCEPTED</code> statuses. Once the restaurant kitchen transitions the order to <code>PREPARING</code>, food preparation has commenced and cancellation is no longer permitted.
        </p>

        <h2 className="font-heading font-bold text-lg text-brand-forest dark:text-white">2. Dispute & Refund Adjudication</h2>
        <p>
          If an order contains missing items, spills, or unacceptable delays, customers may submit a refund dispute claim in the Order Tracking view. Claims are reviewed by administrators and processed via our mock refund provider.
        </p>
      </div>
    </div>
  );
};
