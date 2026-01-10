/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./index.html', './src/**/*.{vue,js,ts,jsx,tsx}'],
  darkMode: 'class', // We will force 'dark' class on the body for the landing page
  theme: {
    extend: {
      colors: {
        // THE BRAND COLORS
        mint: {
          DEFAULT: '#A3E635', // Bright lime green - punchy and vibrant
          glow: '#BEF264', // Even brighter lime for text gradients and glows
          dim: '#84CC16', // Darker lime for borders/backgrounds
          50: '#F7FEE7',
          900: '#365314',
        },
        // THE DARK MODE BASE (Cooler than standard Slate)
        strata: {
          950: '#020617', // Main Background (Abyss)
          900: '#0F172A', // Secondary Surface
          800: '#1E293B', // Card Surface
          700: '#334155', // Borders
        },
        // SEMANTIC COLORS
        pain: '#F43F5E', // Rose-500 (For Bugs/Complaints)
        gold: '#FBBF24', // Amber-400 (For Pricing/Money)
        // NEW ACCENT COLORS (Design System)
        blue: {
          400: '#60A5FA', // Info states
          500: '#3B82F6', // Info primary
        },
        purple: {
          400: '#C084FC', // Premium states
          500: '#A855F7', // Premium primary
        },
      },
      fontFamily: {
        sans: ['Lexend', 'sans-serif'],
      },
      animation: {
        blob: 'blob 7s infinite',
        'fade-up': 'fadeUp 0.5s ease-out forwards',
        'slide-in-right': 'slideInRight 0.3s ease-out',
        'fade-in': 'fadeIn 0.4s ease-out',
      },
      keyframes: {
        blob: {
          '0%': { transform: 'translate(0px, 0px) scale(1)' },
          '33%': { transform: 'translate(30px, -50px) scale(1.1)' },
          '66%': { transform: 'translate(-20px, 20px) scale(0.9)' },
          '100%': { transform: 'translate(0px, 0px) scale(1)' },
        },
        fadeUp: {
          '0%': { opacity: '0', transform: 'translateY(20px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        slideInRight: {
          '0%': { opacity: '0', transform: 'translateX(100%)' },
          '100%': { opacity: '1', transform: 'translateX(0)' },
        },
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
        marquee: {
          '0%': { transform: 'translateX(0%)' },
          '100%': { transform: 'translateX(-50%)' },
        },
        marqueeReverse: {
          '0%': { transform: 'translateX(-50%)' },
          '100%': { transform: 'translateX(0%)' },
        },
      },
      animation: {
        blob: 'blob 7s infinite',
        'fade-up': 'fadeUp 0.5s ease-out forwards',
        'slide-in-right': 'slideInRight 0.3s ease-out',
        'fade-in': 'fadeIn 0.4s ease-out',
        marquee: 'marquee 60s linear infinite',
        'marquee-reverse': 'marqueeReverse 60s linear infinite',
      },
    },
  },
  plugins: [],
}
