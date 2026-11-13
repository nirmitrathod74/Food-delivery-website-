import React from 'react';
import { Link } from 'react-router-dom';
import { ArrowLeft, Search, Utensils } from 'lucide-react';

export const NotFoundPage: React.FC = () => {
  return (
    <div className="min-h-[70vh] flex items-center justify-center p-4 text-center">
      <div className="max-w-md space-y-6">
        <div className="w-24 h-24 rounded-3xl bg-brand-mint dark:bg-dark-card text-brand-green mx-auto flex items-center justify-center font-heading font-black text-4xl shadow-soft">
          404
        </div>
        
        <div className="space-y-2">
          <h1 className="font-heading font-black text-2xl sm:text-3xl text-brand-forest dark:text-white">
            Page Off the Menu
          </h1>
          <p className="text-xs text-brand-text-secondary leading-relaxed">
            The page you're searching for seems to have been eaten or moved to a different kitchen.
          </p>
        </div>

        <div className="flex flex-col sm:flex-row items-center justify-center gap-3 pt-2">
          <Link
            to="/"
            className="w-full sm:w-auto py-3 px-6 rounded-2xl bg-brand-forest text-brand-mint font-heading font-bold text-xs uppercase tracking-wider flex items-center justify-center gap-2"
          >
            <ArrowLeft className="w-4 h-4" />
            <span>Return Home</span>
          </Link>

          <Link
            to="/restaurants"
            className="w-full sm:w-auto py-3 px-6 rounded-2xl bg-brand-green hover:bg-brand-green-dark text-brand-forest font-heading font-bold text-xs uppercase tracking-wider flex items-center justify-center gap-2 shadow-soft"
          >
            <Utensils className="w-4 h-4" />
            <span>Browse Restaurants</span>
          </Link>
        </div>
      </div>
    </div>
  );
};
