/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{vue,js,ts,jsx,tsx}'],
  theme: {
    extend: {
      fontFamily: {
        barlow: ['Barlow', 'sans-serif'],
        poppins: ['Poppins', 'sans-serif'],
        sans: ['Barlow', 'sans-serif'],
      },
      colors:{
        gray:{
          50: 'rgba(131, 131, 131, 0.1)',
          100: 'rgba(131, 131, 131, 0.2)',
          200: 'rgba(131, 131, 131, 0.3)',
          300: 'rgba(131, 131, 131, 0.35)',
          400: 'rgba(131, 131, 131, 0.4)', 
          500: 'rgba(131, 131, 131, 0.5)',
          600: 'rgba(131, 131, 131, 0.6)',
          700: 'rgba(131, 131, 131, 0.7)',
          800: 'rgba(131, 131, 131, 0.8)',
          900: 'rgba(131, 131, 131, 0.9)',
        }
      }
    },
  },
  plugins: [],
};