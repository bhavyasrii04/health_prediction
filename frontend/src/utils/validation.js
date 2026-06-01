const RULES = {
  full_name: { required: true, maxLength: 120, label: "Full Name" },
  date_of_birth: { required: true, label: "Date of Birth" },
  email: {
    required: true,
    pattern: /^[^\s@]+@[^\s@]+\.[^\s@]+$/,
    label: "Email",
  },
  glucose: { required: true, min: 50, max: 500, label: "Glucose" },
  haemoglobin: { required: true, min: 5, max: 20, label: "Haemoglobin" },
  cholesterol: { required: true, min: 100, max: 400, label: "Cholesterol" },
};

export function validatePatientForm(values) {
  const errors = {};

  for (const [field, rule] of Object.entries(RULES)) {
    const raw = values[field];
    const value = typeof raw === "string" ? raw.trim() : raw;

    if (rule.required && (value === "" || value == null)) {
      errors[field] = `${rule.label} is required`;
      continue;
    }

    if (field === "full_name" && value && value.length > rule.maxLength) {
      errors[field] = `Maximum ${rule.maxLength} characters`;
    }

    if (field === "email" && value && !rule.pattern.test(value)) {
      errors[field] = "Enter a valid email";
    }

    if (field === "date_of_birth" && value) {
      const dob = new Date(value);
      const today = new Date();
      today.setHours(23, 59, 59, 999);
      if (Number.isNaN(dob.getTime())) errors[field] = "Invalid date";
      else if (dob > today) errors[field] = "Cannot be in the future";
    }

    if (["glucose", "haemoglobin", "cholesterol"].includes(field) && value !== "") {
      const num = Number(value);
      if (Number.isNaN(num)) errors[field] = "Must be a number";
      else if (num < rule.min || num > rule.max) {
        errors[field] = `Range: ${rule.min}–${rule.max}`;
      }
    }
  }

  return errors;
}

export function hasErrors(errors) {
  return Object.keys(errors).length > 0;
}
