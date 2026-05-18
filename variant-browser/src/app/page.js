
export default function VariantBrowser() {
  return <div className="min-h-screen bg-gray-50">
    <header className="bg-red-700 text-white p-4 text-xl font-bold">Shifa - Genomic Variant Browser</header>
    <main className="p-4 max-w-6xl mx-auto">
      <div className="bg-white rounded-lg shadow p-4 mb-4">
        <h2 className="font-semibold mb-2">GA4GH Beacon Query</h2>
        <div className="grid grid-cols-4 gap-2">
          <input className="border p-2 rounded" placeholder="chr (e.g. 17)" />
          <input className="border p-2 rounded" placeholder="Start" type="number" />
          <input className="border p-2 rounded" placeholder="End" type="number" />
          <button className="bg-red-600 text-white p-2 rounded hover:bg-red-700">Query</button>
        </div>
      </div>
      <div className="bg-white rounded-lg shadow p-4">
        <h3 className="font-semibold mb-2">Results</h3>
        <p className="text-gray-500">Submit a query to search variants across GCC populations</p>
      </div>
    </main>
  </div>;
}