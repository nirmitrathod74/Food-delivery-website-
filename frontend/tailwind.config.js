/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        brand: {
          green: '#3DDC91',
          'green-dark': '#2CB776',
          mint: '#EAF8F2',
          forest: '#102A26',
          yellow: '#FFD95A',
          coral: '#FF8B76',
          bg: '#FAFCFA',
          'text-primary': '#17231F',
          'text-secondary': '#68756F',
          border: '#E5ECE8',
        },
        dark: {
          bg: '#0C1816',
          surface: '#122421',
          card: '#18302C',
          border: '#22443E',
          'text-primary': '#EAF8F2',
          'text-secondary': '#A2B5AD',
        }
      },
      fontFamily: {
        heading: ['Manrope', 'sans-serif'],
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      boxShadow: {
        'soft': '0 4px 20px -2px rgba(16, 42, 38, 0.05)',
        'card': '0 6px 24px -4px rgba(16, 42, 38, 0.08)',
        'elevated': '0 12px 32px -4px rgba(16, 42, 38, 0.12)',
      }
    },
  },
  plugins: [],
}
