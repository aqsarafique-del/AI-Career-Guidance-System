import { Component } from 'react'

/**
 * React error boundary that catches rendering errors anywhere below it,
 * logs them, and shows a friendly UI with a retry button instead of a blank
 * white screen.
 */
export default class ErrorBoundary extends Component {
  state = { hasError: false, errorMessage: null }

  static getDerivedStateFromError(error) {
    return {
      hasError: true,
      errorMessage: error.message || 'Something went wrong.',
    }
  }

  componentDidCatch(error, errorInfo) {
    console.error('ErrorBoundary caught an error:', error, errorInfo)
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="max-w-md mx-auto mt-20 bg-white p-8 rounded shadow text-center">
          <h2 className="text-lg font-bold text-red-600 mb-2">Something went wrong</h2>
          <p className="text-gray-600 mb-6">{this.state.errorMessage}</p>
          <button
            onClick={() => {
              this.setState({ hasError: false, errorMessage: null })
              window.location.reload()
            }}
            className="bg-indigo-600 text-white px-6 py-2 rounded"
          >
            Reload page
          </button>
        </div>
      )
    }

    return this.props.children
  }
}
