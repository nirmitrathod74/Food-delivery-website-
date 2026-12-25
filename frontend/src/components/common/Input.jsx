import React, { useState } from 'react';
import { Eye, EyeOff, AlertCircle } from 'lucide-react';

/**
 * Standardized Tiffin Form Input Component
 * Specifications:
 * - Height: 50px (48–52px range)
 * - Horizontal padding: 14–16px (pl-11 when icon present, pr-11 when eye toggle present)
 * - Border radius: 2px (rounded-sm)
 * - Border: 1px solid #E1E4E9
 * - Background: white (#FFFFFF)
 * - Font size: 14px (14–15px range)
 * - Focus state: #526B8A border with restrained blue/slate ring
 * - Hover state: subtle border darkening
 * - Vertically centered icons and text
 */
export default function Input({
  id,
  name,
  label,
  type = 'text',
  value,
  onChange,
  placeholder,
  error,
  required = false,
  disabled = false,
  autoComplete,
  icon: Icon,
  helperText,
  className = '',
  ...props
}) {
  const [showPassword, setShowPassword] = useState(false);
  const isPassword = type === 'password';
  const effectiveType = isPassword ? (showPassword ? 'text' : 'password') : type;

  return (
    <div className={`space-y-1.5 font-sans ${className}`}>
      {/* Label outside and above input */}
      {label && (
        <label
          htmlFor={id}
          className="block text-[13px] font-semibold text-[#263746] leading-none"
        >
          {label} {required && <span className="text-[#B54738] ml-0.5" aria-hidden="true">*</span>}
        </label>
      )}

      {/* Input container */}
      <div className="relative">
        {/* Leading icon if provided - perfectly centered */}
        {Icon && (
          <div className="absolute left-3.5 top-1/2 -translate-y-1/2 flex items-center pointer-events-none text-[#667786]">
            <Icon size={18} strokeWidth={1.75} />
          </div>
        )}

        <input
          id={id}
          name={name || id}
          type={effectiveType}
          value={value}
          onChange={onChange}
          placeholder={placeholder}
          required={required}
          disabled={disabled}
          autoComplete={autoComplete}
          aria-invalid={error ? 'true' : 'false'}
          aria-describedby={error ? `${id}-error` : helperText ? `${id}-helper` : undefined}
          className={`w-full h-[46px] text-[14px] leading-normal text-[#263746] bg-white border rounded-sm transition-colors duration-150 font-sans placeholder:text-[#8B98A4] focus:outline-none ${Icon ? 'pl-11' : 'pl-3.5'
            } ${isPassword ? 'pr-11' : 'pr-3.5'} ${error
              ? 'border-[#B54738] focus:border-[#B54738] focus:ring-2 focus:ring-[#B54738]/20'
              : 'border-[#E9E5DF] hover:border-[#3B73A5]/50 focus:border-[#3B73A5] focus:ring-2 focus:ring-[#BADDFF]'
            } ${disabled ? 'bg-[#F8F9FA] text-[#8B98A4] cursor-not-allowed border-[#E9E5DF]' : ''}`}
          {...props}
        />

        {/* Accessible Password Visibility Toggle - perfectly centered */}
        {isPassword && !disabled && (
          <button
            type="button"
            tabIndex={-1}
            onClick={() => setShowPassword((prev) => !prev)}
            className="absolute right-3.5 top-1/2 -translate-y-1/2 flex items-center text-[#667786] hover:text-[#263746] transition-colors cursor-pointer p-1 rounded focus:outline-none"
            aria-label={showPassword ? 'Hide password' : 'Show password'}
          >
            {showPassword ? (
              <EyeOff size={18} strokeWidth={1.75} />
            ) : (
              <Eye size={18} strokeWidth={1.75} />
            )}
          </button>
        )}
      </div>

      {/* Error Message */}
      {error && (
        <p
          id={`${id}-error`}
          role="alert"
          className="text-[12px] text-[#B54738] flex items-center gap-1 font-medium pt-0.5"
        >
          <AlertCircle size={13} strokeWidth={2} className="shrink-0" />
          <span>{error}</span>
        </p>
      )}

      {/* Helper Text */}
      {!error && helperText && (
        <p id={`${id}-helper`} className="text-[12px] text-[#667786]">
          {helperText}
        </p>
      )}
    </div>
  );
}
