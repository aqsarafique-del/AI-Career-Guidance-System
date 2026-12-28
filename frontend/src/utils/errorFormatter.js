/**
 * Error formatting utilities for consistent API error handling.
 *
 * Converts FastAPI/Pydantic validation errors and HTTP status codes into
 * friendly, user-facing messages.
 */

/**
 * Format a FastAPI 422 validation error array into a human-readable message.
 * FastAPI sends detail as a list of {loc: [...], msg: string, type: string}.
 */
function formatValidationError(detail) {
  if (!Array.isArray(detail) || detail.length === 0) {
    return "Invalid request. Please check your input and try again.";
  }

  const first = detail[0];
  const loc = Array.isArray(first.loc) ? first.loc.join(".") : String(first.loc);
  const msg = String(first.msg || "");

  // Map common Pydantic messages to friendly user text.
  const friendly = {
    "field required": "This field is required.",
    "value is not a valid email": "Please enter a valid email address.",
    "value is not a valid list": "Please enter a valid list.",
    "string too short": "This value is too short.",
  };

  if (friendly[msg]) {
    return friendly[msg];
  }

  // Password length messages
  if (msg.includes("at least 6 characters") || msg.includes("at least 6")) {
    return "Password must be at least 6 characters long.";
  }
  if (msg.includes("at least 8 characters") || msg.includes("at least 8")) {
    return "Password must be at least 8 characters long.";
  }

  return `${loc ? loc.charAt(0).toUpperCase() + loc.slice(1) : "Field"}: ${msg}`;
}

/**
 * Parse an Axios error into a friendly message and optional field errors.
 * Returns { message, fieldErrors } where fieldErrors maps field name -> message.
 */
export function formatApiError(err) {
  // Network error / no response
  if (!err || !err.response) {
    if (err && err.code === "ECONNREFUSED") {
      return {
        message:
          "Unable to connect to the server. Please make sure the backend is running and try again.",
        fieldErrors: {},
        status: null,
        networkError: true,
      };
    }
    return {
      message: "An unexpected error occurred. Please try again later.",
      fieldErrors: {},
      status: null,
      networkError: true,
    };
  }

  const { status, data } = err.response;
  let message = "";
  let fieldErrors = {};

  switch (status) {
    case 400:
      message =
        typeof data === "string"
          ? data
          : data && data.detail
          ? String(data.detail)
          : "Invalid request. Please check your input.";
      break;
    case 401:
      message =
        "Your session has expired or you are not logged in. Please log in again.";
      break;
    case 403:
      message =
        "You do not have permission to perform this action.";
      break;
    case 404:
      message =
        typeof data === "string"
          ? data
          : data && data.detail
          ? String(data.detail)
          : "The requested resource was not found.";
      break;
    case 409:
      message =
        typeof data === "string"
          ? data
          : data && data.detail
          ? String(data.detail)
          : "A conflict occurred. Please try again.";
      break;
    case 422: {
      // FastAPI validation error: detail is an array of {loc, msg, type}
      const detail = data && data.detail ? data.detail : [];
      if (Array.isArray(detail) && detail.length > 0) {
        message = "Please fix the following error(s):";
        detail.forEach((errItem) => {
          const loc = Array.isArray(errItem.loc) ? errItem.loc : [errItem.loc];
          // Skip the leading 'body' element if present
          const field = loc.length > 1 ? loc[loc.length - 1] : loc[0];
          fieldErrors[String(field)] = formatValidationError(detail);
          if (!message || message === "Please fix the following error(s):") {
            message = formatValidationError([errItem]);
          }
        });
      } else {
        message = "Invalid input. Please check your entries and try again.";
      }
      break;
    }
    case 429:
      message = "Too many requests. Please wait a moment and try again.";
      break;
    case 500:
      message =
        "The server encountered an error. Please try again later.";
      break;
    default:
      message =
        typeof data === "string"
          ? data
          : data && data.detail
          ? String(data.detail)
          : `An error occurred (status ${status}).`;
  }

  return { message, fieldErrors, status, networkError: false };
}

/**
 * Convenience: extract a single friendly message from an Axios error.
 */
export function getErrorMessage(err) {
  return formatApiError(err).message;
}
