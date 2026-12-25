import { useState, useEffect } from 'react'

interface MerchantProduct {
  id: string
  title: string
  category?: string
  is_published?: boolean
}

export const MerchantDashboard = () => {
  const [products, setProducts] = useState<MerchantProduct[]>([])
  const [loading, setLoading] = useState(true)

  // Fetch products for this merchant
  useEffect(() => {
    fetch('/api/v1/products', {
      credentials: 'include',
    })
      .then((res) => res.json())
      .then((data) => {
        setProducts(data)
        setLoading(false)
      })
      .catch((err) => {
        console.error('Error fetching products:', err)
        setLoading(false)
      })
  }, [])

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4">
        {/* Header */}
        <header className="border-b border-gray-200 pb-4 mb-6">
          <h2 className="text-2xl font-bold text-indigo-600">
            Merchant Dashboard
          </h2>
        </header>

        {/* Products Grid */}
        <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {loading ? (
            <div className="col-span-2">
              <div className="py-12 text-center">
                <svg
                  className="mx-auto mb-4 text-gray-300 w-12 h-12 animate-spin"
                  viewBox="0 0 24 24"
                >
                  <circle
                    className="stroke-current stroke-2 fill-none"
                    cx="12"
                    cy="12"
                    r="10"
                  />
                </svg>
                <p className="mt-2 text-gray-500">Loading products...</p>
              </div>
            </div>
          ) : products.length === 0 ? (
            <div className="col-span-2">
              <div className="py-12 text-center text-gray-500">
                <p>No products found.</p>
                <button
                  className="mt-3 inline-flex items-center justify-center rounded-md border-2 border-indigo-600 bg-indigo-600 py-2 px-4 text-sm font-medium text-indigo-500 hover:bg-indigo-600 transition-colors">
                    Add First Product
                </button>
              </div>
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-4">
              {products.map((product) => {
                    return (
                      <div
                        key={product.id}
                        className="border rounded-xl p-5 hover:bg-white transition-shadow duration-300"
                      >
                        <h3 className="text-lg font-medium text-gray-900 mb-1">
                          {product.title}
                        </h3>
                        <p className="text-sm text-gray-500 mb-1">
                          Category: {product.category || 'Uncategorized'}
                        </p>
                        <p className="text-xs text-gray-400">
                          Published: {product.is_published ? 'Yes' : 'No'}
                        </p>
                        <button
                          className="mt-2 inline-flex items-center justify-center rounded-md border-2 border-indigo-600 bg-indigo-600 py-1 px-2 text-xs font-medium text-indigo-500 hover:bg-indigo-600 transition-colors">
                          Edit
                        </button>
                        <button
                          className="mt-2 inline-flex items-center justify-center rounded-md border border-indigo-600 py-1 px-2 text-xs font-medium text-indigo-500 hover:bg-indigo-100 transition-colors">
                          View Details
                        </button>
                      </div>
                    )
              })}
            </div>
          )}
        </section>

        {/* CTA Section */}
        <section className="mt-8 p-6 rounded-2xl bg-white/50 backdrop-blur-sm border border-indigo-20/10">
          <h3 className="text-xl font-medium text-indigo-600 mb-3">
            Add Products via CSV Feed
          </h3>
          <p className="text-gray-500 mb-4">
            Upload a CSV file to quickly add multiple products to your catalogue
          </p>
          <button
            className="w-full inline-flex items-center justify-center rounded-md border-2 border-indigo-600 bg-indigo-600 py-2.5 px-5 text-sm font-medium text-indigo-500 hover:bg-indigo-600 transition-colors">
            Upload CSV Feed
          </button>
        </section>
      </div>
    </div>
  )
}