/** @type {import('tailwindcss').Config} */
export default {
  darkMode: 'media',
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        primary: '#16a34a',
        accent: '#7c3aed',
        danger: '#dc2626',
        warn: '#d97706'
      },
      borderRadius: {
        xl: '12px',
        '2xl': '16px'
      },
      fontFamily: {
        sans: ['Inter', 'sans-serif']
      }
    }
  },
  plugins: []
}
