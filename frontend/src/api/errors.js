// Turns backend error codes (docs/API.md) into friendly messages for students.

const FRIENDLY_MESSAGES = {
  INVALID_CREDENTIALS: "Incorrect email or password.",
  EMAIL_ALREADY_REGISTERED: "An account with this email already exists.",
  COURSE_NOT_FOUND: "This course could not be found.",
  LECTURE_NOT_FOUND: "This lecture could not be found.",
  FLASHCARD_NOT_FOUND: "This flashcard could not be found.",
  STUDY_MATERIALS_NOT_FOUND: "Study materials have not been generated yet.",
  GENERATION_IN_PROGRESS: "Study materials are already being generated. Please wait a moment and try again.",
  GENERATION_BUSY: "The AI service is busy right now. Please try again in a minute.",
  PDF_TOO_LARGE: "This PDF is larger than the 10 MB limit.",
  UNSUPPORTED_FILE_TYPE: "Please upload a PDF file.",
  INVALID_PDF: "This PDF could not be read. Scanned or encrypted PDFs are not supported.",
  EXTRACTION_LIMIT_EXCEEDED: "This PDF contains too much text. Try splitting it into smaller lectures.",
  PDF_SERVICE_UNAVAILABLE: "PDF processing is not available right now. Please try again later.",
  PDF_SERVICE_FAILURE: "PDF processing failed. Please try again later.",
  AI_SERVICE_UNAVAILABLE: "The AI service is not available right now. Please try again later.",
  AI_PROVIDER_FAILURE: "The AI could not generate study materials. Please try again.",
  AI_TIMEOUT: "Generation took too long. Please try again.",
  INVALID_QUIZ_ANSWERS: "Please answer every question before submitting.",
  INVALID_REQUEST: "Some of the information you entered is not valid.",
  INTERNAL_ERROR: "Something went wrong on our side. Please try again.",
  NETWORK_ERROR: "Cannot reach the StudyPoint server. Check that the backend is running.",
};

export class ApiError extends Error {
  constructor(status, code, message) {
    super(message);
    this.name = "ApiError";
    this.status = status;
    this.code = code;
  }
}

export function friendlyMessage(error) {
  if (error instanceof ApiError) {
    return FRIENDLY_MESSAGES[error.code] || error.message || FRIENDLY_MESSAGES.INTERNAL_ERROR;
  }
  return FRIENDLY_MESSAGES.INTERNAL_ERROR;
}

// Wraps an async action so any failure is re-thrown as an Error with a friendly message.
export function withFriendlyError(action) {
  return async (...args) => {
    try {
      return await action(...args);
    } catch (err) {
      throw new Error(friendlyMessage(err), { cause: err });
    }
  };
}
