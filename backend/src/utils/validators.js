export function requiredText(value, label, max = 1000) {
  if (typeof value !== 'string' || !value.trim()) {
    const error = new Error(`${label} is required.`); error.status = 400; throw error;
  }
  if (value.trim().length > max) {
    const error = new Error(`${label} must be ${max} characters or fewer.`); error.status = 400; throw error;
  }
  return value.trim();
}
