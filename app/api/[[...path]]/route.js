import { MongoClient } from 'mongodb'
import { v4 as uuidv4 } from 'uuid'
import { NextResponse } from 'next/server'
import bcrypt from 'bcryptjs'

// MongoDB connection
let client
let db

async function connectToMongo() {
  if (!client) {
    client = new MongoClient(process.env.MONGO_URL)
    await client.connect()
    db = client.db(process.env.DB_NAME)
  }
  return db
}

// Helper function to handle CORS
function handleCORS(response) {
  response.headers.set('Access-Control-Allow-Origin', process.env.CORS_ORIGINS || '*')
  response.headers.set('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
  response.headers.set('Access-Control-Allow-Headers', 'Content-Type, Authorization')
  response.headers.set('Access-Control-Allow-Credentials', 'true')
  return response
}

// OPTIONS handler for CORS
export async function OPTIONS() {
  return handleCORS(new NextResponse(null, { status: 200 }))
}

// Route handler function
async function handleRoute(request, { params }) {
  const { path = [] } = params
  const route = `/${path.join('/')}`
  const method = request.method

  try {
    const db = await connectToMongo()

    // Root endpoint
    if (route === '/' && method === 'GET') {
      return handleCORS(NextResponse.json({ message: "Budget Tracker API" }))
    }

    // Authentication endpoints
    if (route === '/auth' && method === 'POST') {
      const body = await request.json()
      const { action, email, password } = body

      if (action === 'register') {
        // Check if user already exists
        const existingUser = await db.collection('users').findOne({ email })
        if (existingUser) {
          return handleCORS(NextResponse.json(
            { error: "User already exists" }, 
            { status: 400 }
          ))
        }

        // Hash password and create user
        const hashedPassword = await bcrypt.hash(password, 10)
        const user = {
          id: uuidv4(),
          email,
          password: hashedPassword,
          createdAt: new Date()
        }

        await db.collection('users').insertOne(user)

        // Return user without password
        const { password: _, ...userWithoutPassword } = user
        return handleCORS(NextResponse.json({ user: userWithoutPassword }))

      } else if (action === 'login') {
        // Find user and verify password
        const user = await db.collection('users').findOne({ email })
        if (!user || !await bcrypt.compare(password, user.password)) {
          return handleCORS(NextResponse.json(
            { error: "Invalid credentials" }, 
            { status: 401 }
          ))
        }

        // Return user without password
        const { password: _, ...userWithoutPassword } = user
        return handleCORS(NextResponse.json({ user: userWithoutPassword }))
      }

      return handleCORS(NextResponse.json(
        { error: "Invalid action" }, 
        { status: 400 }
      ))
    }

    // Expenses endpoints
    if (route === '/expenses') {
      if (method === 'GET') {
        const expenses = await db.collection('expenses')
          .find({})
          .sort({ date: -1 })
          .limit(1000)
          .toArray()

        const cleanedExpenses = expenses.map(({ _id, ...rest }) => rest)
        return handleCORS(NextResponse.json(cleanedExpenses))
      }

      if (method === 'POST') {
        const body = await request.json()
        const expense = {
          id: uuidv4(),
          description: body.description,
          amount: parseFloat(body.amount),
          category: body.category,
          date: body.date,
          notes: body.notes || '',
          createdAt: new Date()
        }

        await db.collection('expenses').insertOne(expense)
        const { _id, ...cleanedExpense } = expense
        return handleCORS(NextResponse.json(cleanedExpense))
      }

      if (method === 'DELETE') {
        const url = new URL(request.url)
        const expenseId = url.searchParams.get('id')

        if (!expenseId) {
          return handleCORS(NextResponse.json(
            { error: "Expense ID is required" }, 
            { status: 400 }
          ))
        }

        const result = await db.collection('expenses').deleteOne({ id: expenseId })
        
        if (result.deletedCount === 0) {
          return handleCORS(NextResponse.json(
            { error: "Expense not found" }, 
            { status: 404 }
          ))
        }

        return handleCORS(NextResponse.json({ message: "Expense deleted successfully" }))
      }
    }

    // Categories endpoints
    if (route === '/categories') {
      if (method === 'GET') {
        const categories = await db.collection('categories')
          .find({})
          .toArray()

        const cleanedCategories = categories.map(({ _id, ...rest }) => rest)
        return handleCORS(NextResponse.json(cleanedCategories))
      }

      if (method === 'POST') {
        const body = await request.json()
        
        // Check if category already exists
        const existingCategory = await db.collection('categories').findOne({ name: body.name })
        if (existingCategory) {
          const { _id, ...cleanedCategory } = existingCategory
          return handleCORS(NextResponse.json(cleanedCategory))
        }

        const category = {
          id: uuidv4(),
          name: body.name,
          color: body.color || `hsl(${Math.random() * 360}, 70%, 60%)`,
          createdAt: new Date()
        }

        await db.collection('categories').insertOne(category)
        const { _id, ...cleanedCategory } = category
        return handleCORS(NextResponse.json(cleanedCategory))
      }
    }

    // Budget endpoints
    if (route === '/budget') {
      if (method === 'GET') {
        const budget = await db.collection('budgets').findOne({})
        if (!budget) {
          return handleCORS(NextResponse.json({ amount: 0 }))
        }
        const { _id, ...cleanedBudget } = budget
        return handleCORS(NextResponse.json(cleanedBudget))
      }

      if (method === 'POST') {
        const body = await request.json()
        const budgetData = {
          id: uuidv4(),
          amount: parseFloat(body.amount),
          month: new Date().getMonth(),
          year: new Date().getFullYear(),
          updatedAt: new Date()
        }

        // Update or insert budget for current month
        await db.collection('budgets').replaceOne(
          { 
            month: budgetData.month, 
            year: budgetData.year 
          },
          budgetData,
          { upsert: true }
        )

        const { _id, ...cleanedBudget } = budgetData
        return handleCORS(NextResponse.json(cleanedBudget))
      }
    }

    // Analytics endpoints
    if (route === '/analytics' && method === 'GET') {
      const currentMonth = new Date().getMonth()
      const currentYear = new Date().getFullYear()

      // Get current month expenses - handle string dates
      const expenses = await db.collection('expenses')
        .find({
          $expr: {
            $and: [
              { $eq: [{ $month: { $dateFromString: { dateString: "$date" } } }, currentMonth + 1] },
              { $eq: [{ $year: { $dateFromString: { dateString: "$date" } } }, currentYear] }
            ]
          }
        })
        .toArray()

      // Calculate category totals
      const categoryTotals = {}
      expenses.forEach(expense => {
        if (categoryTotals[expense.category]) {
          categoryTotals[expense.category] += expense.amount
        } else {
          categoryTotals[expense.category] = expense.amount
        }
      })

      // Get categories with colors
      const categories = await db.collection('categories').find({}).toArray()
      const categoryColors = {}
      categories.forEach(cat => {
        categoryColors[cat.name] = cat.color
      })

      const analytics = {
        totalSpent: expenses.reduce((sum, exp) => sum + exp.amount, 0),
        categoryBreakdown: Object.entries(categoryTotals).map(([name, value]) => ({
          name,
          value,
          color: categoryColors[name] || `hsl(${Math.random() * 360}, 70%, 60%)`
        })),
        expenseCount: expenses.length
      }

      return handleCORS(NextResponse.json(analytics))
    }

    // Route not found
    return handleCORS(NextResponse.json(
      { error: `Route ${route} not found` }, 
      { status: 404 }
    ))

  } catch (error) {
    console.error('API Error:', error)
    return handleCORS(NextResponse.json(
      { error: "Internal server error" }, 
      { status: 500 }
    ))
  }
}

// Export all HTTP methods
export const GET = handleRoute
export const POST = handleRoute
export const PUT = handleRoute
export const DELETE = handleRoute
export const PATCH = handleRoute