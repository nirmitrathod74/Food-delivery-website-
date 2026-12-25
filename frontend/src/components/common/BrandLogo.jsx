import React from 'react';
import { Link } from 'react-router-dom';
import tiffinMark from '../../assets/brand/tiffin-mark.svg';
import { BRAND_NAME } from '../../config/brand';

/**
 * Standardized Tiffin Brand Lockup Component
 * Renders the official geometric T logo mark with title-case wordmark.
 */
export default function BrandLogo({ size = 'md', to = '/', showWordmark = true, className = '' }) {
  const markDimensions = {
    sm: 'w-7 h-7',
    md: 'w-[34px] h-[34px] sm:w-[38px] sm:h-[38px]',
    lg: 'w-10 h-10',
  }[size] || 'w-[34px] h-[34px] sm:w-[38px] sm:h-[38px]';

  const textDimensions = {
    sm: 'text-lg',
    md: 'text-[21px] sm:text-[23px]',
    lg: 'text-2xl sm:text-[26px]',
  }[size] || 'text-[21px] sm:text-[23px]';

  const content = (
    <div className={`inline-flex items-center gap-2.5 group select-none ${className}`}>
      <img
        src={tiffinMark}
        alt="Tiffin Logo Mark"
        className={`${markDimensions} object-contain shrink-0 transition-transform group-hover:scale-105 duration-150`}
        width="38"
        height="38"
        loading="eager"
      />
      {showWordmark && (
        <span className={`font-sans font-semibold tracking-tight text-[#3B73A5] ${textDimensions} leading-none`}>
          {BRAND_NAME}
        </span>
      )}
    </div>
  );

  if (to) {
    return (
      <Link to={to} aria-label={`${BRAND_NAME} Home`} className="focus-visible:outline-none">
        {content}
      </Link>
    );
  }

  return content;
}
