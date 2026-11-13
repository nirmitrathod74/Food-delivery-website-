import React, { useState } from 'react';
import { Mail, Phone, MapPin, CheckCircle2 } from 'lucide-react';
import axiosClient from '../../api/axiosClient';

export const ContactPage: React.FC = () => {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [subject, setSubject] = useState('');
  const [message, setMessage] = useState('');
  const [consent, setConsent] = useState(true);
  const [submitted, setSubmitted] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      await axiosClient.post('/contact/', {
        name,
        email,
        subject,
        message,
        consent,
      });
      setSubmitted(true);
    } catch (err: any) {
      alert(err.response?.data?.message || 'Failed to submit enquiry.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-8">
      <div>
        <h1 className="font-heading font-extrabold text-3xl sm:text-4xl text-brand-forest dark:text-white">
          Contact Customer Care
        </h1>
        <p className="text-xs text-brand-text-secondary mt-1">
          Have a question about orders, partnership, or delivery? We're here to help.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-12 gap-8 items-start">
        {/* Info Column */}
        <div className="md:col-span-5 p-6 rounded-3xl bg-brand-forest text-brand-mint space-y-6">
          <h3 className="font-heading font-bold text-lg text-white">Headquarters</h3>
          <div className="space-y-4 text-xs">
            <div className="flex items-start gap-3">
              <MapPin className="w-4 h-4 text-brand-green flex-shrink-0 mt-0.5" />
              <span>BiteMint Tower, SG Highway, Bodakdev, Ahmedabad, Gujarat - 380054, India</span>
            </div>
            <div className="flex items-center gap-3">
              <Mail className="w-4 h-4 text-brand-green flex-shrink-0" />
              <span>support@bitemint.local</span>
            </div>
            <div className="flex items-center gap-3">
              <Phone className="w-4 h-4 text-brand-green flex-shrink-0" />
              <span>+91 79 4000 1234 (10 AM - 11 PM IST)</span>
            </div>
          </div>
        </div>

        {/* Form Column */}
        <div className="md:col-span-7 p-6 rounded-3xl bg-white dark:bg-dark-card border border-brand-border shadow-soft">
          {submitted ? (
            <div className="text-center py-8 space-y-3">
              <CheckCircle2 className="w-10 h-10 text-brand-green mx-auto" />
              <h4 className="font-heading font-bold text-lg text-brand-forest dark:text-white">
                Message Sent Successfully
              </h4>
              <p className="text-xs text-brand-text-secondary">
                Thank you for contacting BiteMint. An agent will respond to {email} within 2 hours.
              </p>
            </div>
          ) : (
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="grid grid-cols-2 gap-3">
                <div className="space-y-1">
                  <label className="text-xs font-semibold text-brand-text-secondary">Your Name</label>
                  <input
                    type="text"
                    required
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
                  />
                </div>
                <div className="space-y-1">
                  <label className="text-xs font-semibold text-brand-text-secondary">Email</label>
                  <input
                    type="email"
                    required
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
                  />
                </div>
              </div>

              <div className="space-y-1">
                <label className="text-xs font-semibold text-brand-text-secondary">Subject</label>
                <input
                  type="text"
                  required
                  placeholder="Order inquiry, partnership..."
                  value={subject}
                  onChange={(e) => setSubject(e.target.value)}
                  className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
                />
              </div>

              <div className="space-y-1">
                <label className="text-xs font-semibold text-brand-text-secondary">Message</label>
                <textarea
                  rows={4}
                  required
                  placeholder="How can we assist you?"
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                  className="w-full p-2.5 rounded-xl border border-brand-border text-xs bg-brand-bg dark:bg-dark-surface"
                />
              </div>

              <div className="flex items-center gap-2">
                <input
                  type="checkbox"
                  id="consent"
                  checked={consent}
                  onChange={(e) => setConsent(e.target.checked)}
                  className="rounded text-brand-green"
                />
                <label htmlFor="consent" className="text-xs text-brand-text-secondary">
                  I agree to the privacy policy and consent to be contacted.
                </label>
              </div>

              <button
                type="submit"
                disabled={loading}
                className="w-full py-3 rounded-2xl bg-brand-green hover:bg-brand-green-dark text-brand-forest font-heading font-bold text-xs uppercase tracking-wider shadow-soft transition-all"
              >
                {loading ? 'Sending...' : 'Send Inquiry'}
              </button>
            </form>
          )}
        </div>
      </div>
    </div>
  );
};
