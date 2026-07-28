import { useEffect, useState } from 'react'

const API_BASE_URL =
  import.meta.env.VITE_API_URL || import.meta.env.VITE_API_BASE_URL || 'https://project-sde.onrender.com'
const SAMPLE_PRODUCT = {
  name: 'Florentine Wooden Salad Bowl',
  description:
    'A match made in summer - salads and wooden bowls. Handpainted on mango wood, this compact salad bowl serves a supper for two.',
}

export default function App() {
  const [productName, setProductName] = useState(SAMPLE_PRODUCT.name)
  const [productDescription, setProductDescription] = useState(SAMPLE_PRODUCT.description)
  const [productImage, setProductImage] = useState(null)
  const [imagePreviewUrl, setImagePreviewUrl] = useState('')
  const [jobs, setJobs] = useState([])
  const [selectedJobId, setSelectedJobId] = useState(null)
  const [currentStatus, setCurrentStatus] = useState('')
  const [generatedPrompt, setGeneratedPrompt] = useState('')
  const [generatedImageUrl, setGeneratedImageUrl] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const canSubmit = productName.trim() && productDescription.trim() && productImage && !loading

  useEffect(() => {
    async function loadJobs() {
      try {
        const response = await fetch(`${API_BASE_URL}/jobs`)
        if (!response.ok) return
        const payload = await response.json()
        setJobs(
          payload.map((job) => ({
            jobId: job.job_id,
            productName: job.product_name,
            status: job.status,
          }))
        )
      } catch {
        // Silently fail — jobs will start empty if backend is offline
      }
    }
    loadJobs()
  }, [])

  async function handleFileChange(event) {
    const file = event.target.files?.[0]
    if (!file) {
      return
    }

    setProductImage(file)
    setImagePreviewUrl(URL.createObjectURL(file))
    setError('')
  }

  async function handleViewResult(jobId) {
    setError('')

    try {
      const response = await fetch(`${API_BASE_URL}/jobs/${jobId}`)
      if (!response.ok) {
        const payload = await response.json().catch(() => null)
        throw new Error(payload?.detail || 'Failed to fetch job details.')
      }

      const payload = await response.json()
      setSelectedJobId(jobId)
      setCurrentStatus(payload.status)
      setGeneratedPrompt(payload.generated_prompt || '')
      setGeneratedImageUrl(payload.generated_image_url || '')

      setJobs((previousJobs) =>
        previousJobs.map((job) =>
          job.jobId === jobId
            ? {
                ...job,
                status: payload.status,
              }
            : job,
        ),
      )
    } catch (viewError) {
      setError(viewError.message)
    }
  }

  async function handleDeleteJob(jobId) {
    setError('')

    try {
      const response = await fetch(`${API_BASE_URL}/jobs/${jobId}`, {
        method: 'DELETE',
      })

      if (!response.ok) {
        const payload = await response.json().catch(() => null)
        throw new Error(payload?.detail || 'Failed to delete job.')
      }

      // Remove from list
      setJobs((previousJobs) => previousJobs.filter((job) => job.jobId !== jobId))

      // If the deleted job is currently shown in Result section, hide the Result section
      if (selectedJobId === jobId) {
        setSelectedJobId(null)
        setCurrentStatus('')
        setGeneratedPrompt('')
        setGeneratedImageUrl('')
      }
    } catch (deleteError) {
      setError(deleteError.message)
    }
  }

  async function handleSubmit(event) {
    event.preventDefault()

    if (!productImage) {
      setError('Please upload a product image.')
      return
    }

    const formData = new FormData()
    formData.append('product_name', productName)
    formData.append('product_description', productDescription)
    formData.append('product_image', productImage)

    setLoading(true)
    setError('')

    try {
      const response = await fetch(`${API_BASE_URL}/generate`, {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        const payload = await response.json().catch(() => null)
        throw new Error(payload?.detail || 'Failed to generate job.')
      }

      const payload = await response.json()
      setJobs((previousJobs) => [
        {
          jobId: payload.job_id,
          productName,
          status: payload.status,
        },
        ...previousJobs,
      ])
    } catch (submitError) {
      setError(submitError.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <main>
      <h1>Mini Content Engine</h1>

      <form className="simple-form" onSubmit={handleSubmit}>
        <label htmlFor="productName">Product Name</label>
        <input
          id="productName"
          type="text"
          value={productName}
          onChange={(event) => setProductName(event.target.value)}
        />

        <label htmlFor="productDescription">Product Description</label>
        <textarea
          id="productDescription"
          rows="5"
          value={productDescription}
          onChange={(event) => setProductDescription(event.target.value)}
        />

        <label htmlFor="productImage">Product Image Upload</label>
        <input id="productImage" type="file" accept="image/*" onChange={handleFileChange} />

        {imagePreviewUrl ? (
          <div className="image-preview-container">
            <label>Uploaded Product Image Preview:</label>
            <img src={imagePreviewUrl} alt="Uploaded Product Preview" className="image-preview" />
          </div>
        ) : null}

        <button type="submit" disabled={!canSubmit}>
          {loading ? 'Generating...' : 'Generate'}
        </button>

        {error ? <p className="error-text">{error}</p> : null}
      </form>

      <h2>Jobs</h2>
      <table>
        <thead>
          <tr>
            <th>Job ID</th>
            <th>Product Name</th>
            <th>Status</th>
            <th>Actions</th>
          </tr>
        </thead>
        <tbody>
          {jobs.length === 0 ? (
            <tr>
              <td colSpan="4">No jobs yet.</td>
            </tr>
          ) : (
            jobs.map((job) => (
              <tr key={job.jobId}>
                <td>{job.jobId}</td>
                <td>{job.productName}</td>
                <td>{job.status}</td>
                <td>
                  <button type="button" onClick={() => handleViewResult(job.jobId)}>
                    View Result
                  </button>
                  <button
                    type="button"
                    className="delete-btn"
                    title="Delete Job"
                    onClick={() => handleDeleteJob(job.jobId)}
                  >
                    ✖
                  </button>
                </td>
              </tr>
            ))
          )}
        </tbody>
      </table>

      {selectedJobId && (
        <section className="result-section">
          <h2>Result</h2>
          <p>Current Status: {currentStatus || '-'}</p>

          <div className="result-field">
            <label htmlFor="generatedPromptBox">Generated Prompt:</label>
            {generatedPrompt ? (
              <textarea
                id="generatedPromptBox"
                readOnly
                rows="4"
                className="prompt-textbox"
                value={generatedPrompt}
              />
            ) : (
              <p>-</p>
            )}
          </div>

          <div className="result-field">
            <label>Generated Image:</label>
            {generatedImageUrl ? (
              <div className="generated-image-container">
                <img
                  className="generated-image"
                  src={generatedImageUrl}
                  alt="Generated content"
                  onError={(e) => {
                    e.target.onerror = null
                    e.target.src = `https://placehold.co/600x400?text=${encodeURIComponent(productName || 'Generated Image')}`
                  }}
                />
              </div>
            ) : (
              <p>-</p>
            )}
          </div>
        </section>
      )}
    </main>
  )
}
