import { useState, useEffect } from 'react'

export const BuyerDashboard = () => {
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(true)
  const [filters, setFilters] = useState({
    category: '' as string,
  })

  // Fetch products from backend
  useEffect(() => {
    fetch('/api/v1/products?category=' + (filters.category || ''), {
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
  }, [filters.category])

  const handleSearch = () => {
    // Trigger re-fetch with new category
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4">
        {/* Header */}
        <header className="border-b border-gray-200 pb-4 mb-6">
          <h2 className="text-2xl font-bold text-indigo-600">
            Welcome Buyer{' '}
            <span className="text-gray-400">({filters.category || 'All Categories'})</span>
          </h2>
          <button
            onClick={() => setFilters((prev) => ({ ...prev, category: '' }))}
            className="inline-flex items-center gap-2 px-3 py-1.5 rounded-md border border-gray-300 text-sm text-gray-500 hover:bg-gray-50 transition-colors"
          >
            Show All
          </button>
        </header>

        {/* Products Grid */}
        <section className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {loading ? (
            <div className="col-span-3">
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
            <div className="col-span-3">
              <div className="py-12 text-center text-gray-500">
                <p>No products found in this category.</p>
                <p>Try a different category: mixer_grinder, microwave_oven, induction_cooker, refrigerator</p>
              </div>
            </div>
          ) : (
            <div className="grid grid-cols-1 gap-4">
              {products.map((product) => {
                // Generate a unique key using product id and index
                const key = product.id + '-' + Math.random().toString(36).substr(2, 9)
                return (
                  <div
                    key={key}
                    className="border rounded-xl p-5 hover:bg-white transition-shadow duration-300"
                  >
                    <h3 className="text-lg font-medium text-gray-900 mb-1">
                      {product.title}
                    </h3>
                    <p className="text-sm text-gray-500 truncate max-w-xs">
                      {product.category || 'Uncategorized'}
                    </p>
                    <p className="text-xs text-gray-400 mt-1">
                      Stock: {product.data_quality_score || 'N/A'}
                    </p>
                    <button
                      onClick={() => alert('Get Quote clicked for ' + product.title)}
                      className="mt-3 inline-flex items-center justify-center rounded-md border-2 border-indigo-600 bg-indigo-600 py-1.5 px-3 text-sm font-medium text-indigo-50 hover:bg-indigo-700 transition-colors"
                    >
                      Get Quote
                    </button>
                  </div>
                )
              })}
            </div>
          )}
        </section>
      </div>
    </div>
  )
}