import './globals.css'

export const metadata = {
  title: 'Budget Tracker - Manage Your Monthly Budget',
  description: 'Track expenses, set budgets, and analyze spending patterns with beautiful charts and insights.',
}

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body className="antialiased">
        {children}
      </body>
    </html>
  )
}