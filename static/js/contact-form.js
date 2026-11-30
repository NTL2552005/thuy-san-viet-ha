const contactForm = document.getElementById('contact-form');

if (contactForm) {
  const nameInput = document.getElementById('contact-name');
  const phoneInput = document.getElementById('contact-phone');
  const emailInput = document.getElementById('contact-email');
  const messageInput = document.getElementById('contact-message');
  const statusMessage = document.getElementById('contact-form-status');
  let hasAttemptedSubmit = false;

  function setFieldError(input, message) {
    const error = document.getElementById(`${input.id}-error`);
    error.textContent = message;
    input.setAttribute('aria-invalid', String(Boolean(message)));
  }

  function validateForm() {
    const name = nameInput.value.trim();
    const phone = phoneInput.value.trim();
    const email = emailInput.value.trim();
    const message = messageInput.value.trim();
    const phonePattern = /^(?:0|\+84)(?:[ .-]?\d){9}$/;
    let isValid = true;

    setFieldError(nameInput, name ? '' : 'Vui lòng nhập họ và tên.');
    setFieldError(messageInput, message ? '' : 'Vui lòng nhập nội dung câu hỏi.');

    if (!name || !message) isValid = false;

    if (!phone && !email) {
      setFieldError(phoneInput, 'Vui lòng nhập số điện thoại hoặc email.');
      setFieldError(emailInput, 'Vui lòng nhập số điện thoại hoặc email.');
      isValid = false;
    } else {
      const phoneIsValid = !phone || phonePattern.test(phone);
      const emailIsValid = !email || !emailInput.validity.typeMismatch;

      setFieldError(phoneInput, phone && !phoneIsValid ? 'Số điện thoại chưa đúng định dạng.' : '');
      setFieldError(emailInput, email && !emailIsValid ? 'Email chưa đúng định dạng.' : '');
      if (!phoneIsValid || !emailIsValid) isValid = false;
    }

    return isValid;
  }

  contactForm.addEventListener('submit', (event) => {
    event.preventDefault();
    hasAttemptedSubmit = true;
    statusMessage.textContent = '';

    if (!validateForm()) {
      const firstInvalidField = contactForm.querySelector('[aria-invalid="true"]');
      if (firstInvalidField) firstInvalidField.focus();
      return;
    }

    statusMessage.textContent = 'Biểu mẫu chưa kết nối hệ thống gửi câu hỏi';
  });

  contactForm.addEventListener('input', () => {
    statusMessage.textContent = '';
    if (hasAttemptedSubmit) validateForm();
  });
}
