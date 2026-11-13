import React from 'react';
import { Link } from 'react-router-dom';
import { Heart, ShieldCheck, MapPin } from 'lucide-react';

export const Footer: React.FC = () => {
  return (
    <footer className="bg-brand-forest text-brand-mint/90 pt-16 pb-12 border-t border-brand-green/20">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-10 pb-12 border-b border-white/10">
          
          {/* Col 1: Brand & Editorial Statement */}
          <div className="lg:col-span-2 space-y-4">
            <div className="flex items-center gap-2">
              <div className="w-9 h-9 rounded-2xl bg-brand-green flex items-center justify-center text-brand-forest font-bold text-xl font-heading">
                B
              </div>
              <span className="font-heading font-extrabold text-2xl text-white tracking-tight">
                Bite<span className="text-brand-green">Mint</span>
              </span>
            </div>
            <p className="text-sm text-brand-mint/70 max-w-sm leading-relaxed">
              India's premium zero-compromise multi-restaurant food delivery network. Crafted for food connoisseurs, powered by open-source geospatial engineering and transparent commerce.
            </p>
            <div className="flex items-center gap-2 text-xs text-brand-yellow font-medium">
              <ShieldCheck className="w-4 h-4" />
              <span>Zero-Cost Open Source Technology Stack</span>
            </div>
          </div>

          {/* Col 2: For Customers */}
          <div>
            <h4 className="font-heading font-semibold text-white text-sm uppercase tracking-wider mb-4">
              Discover
            </h4>
            <ul className="space-y-2.5 text-sm text-brand-mint/70">
              <li><Link to="/restaurants" className="hover:text-brand-green transition-colors">All Restaurants</Link></li>
              <li><Link to="/products" className="hover:text-brand-green transition-colors">Popular Dishes</Link></li>
              <li><Link to="/search" className="hover:text-brand-green transition-colors">Search Foods</Link></li>
              <li><Link to="/account/orders" className="hover:text-brand-green transition-colors">Track Delivery</Link></li>
            </ul>
          </div>

          {/* Col 3: Partners */}
          <div>
            <h4 className="font-heading font-semibold text-white text-sm uppercase tracking-wider mb-4">
              Partnerships
            </h4>
            <ul className="space-y-2.5 text-sm text-brand-mint/70">
              <li><Link to="/restaurant/onboarding" className="hover:text-brand-green transition-colors">Restaurant Sign Up</Link></li>
              <li><Link to="/delivery/onboarding" className="hover:text-brand-green transition-colors">Ride with BiteMint</Link></li>
              <li><Link to="/admin" className="hover:text-brand-green transition-colors">Admin Gateway</Link></li>
              <li><Link to="/contact" className="hover:text-brand-green transition-colors">Contact Support</Link></li>
            </ul>
          </div>

          {/* Col 4: Legal & Policies */}
          <div>
            <h4 className="font-heading font-semibold text-white text-sm uppercase tracking-wider mb-4">
              Legal & Trust
            </h4>
            <ul className="space-y-2.5 text-sm text-brand-mint/70">
              <li><Link to="/privacy-policy" className="hover:text-brand-green transition-colors">Privacy Policy</Link></li>
              <li><Link to="/terms-and-conditions" className="hover:text-brand-green transition-colors">Terms of Service</Link></li>
              <li><Link to="/refund-policy" className="hover:text-brand-green transition-colors">Refund Guidelines</Link></li>
              <li><Link to="/cookie-policy" className="hover:text-brand-green transition-colors">Cookie Policy</Link></li>
            </ul>
          </div>

        </div>

        {/* Lower Row: Attribution & Copyright */}
        <div className="pt-8 flex flex-col sm:flex-row items-center justify-between text-xs text-brand-mint/60 gap-4">
          <p>© {new Date().getFullYear()} BiteMint Technologies Pvt. Ltd. All rights reserved.</p>
          <div className="flex items-center gap-4">
            <span className="flex items-center gap-1">
              Made with <Heart className="w-3.5 h-3.5 text-brand-coral fill-brand-coral" /> for India
            </span>
            <span>•</span>
            <span className="text-brand-mint/80">
              Map Data: © <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noreferrer" className="underline hover:text-brand-green">OpenStreetMap</a> contributors
            </span>
          </div>
        </div>
      </div>
    </footer>
  );
};
