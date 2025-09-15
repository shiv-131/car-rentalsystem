
    // Select elements
    const emailInput = document.getElementById('email');
    const passwordInput = document.getElementById('password');
    const phoneInput = document.getElementById('phone');

    const emailError = document.getElementById('email-error');
    const passwordError = document.getElementById('password-error');
    const phoneError = document.getElementById('phone-error');

    const signupForm = document.getElementById('signup-form');

    // Define patterns
    const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    const passwordPattern = /^(?=.*\d)(?=.*[a-z])(?=.*[A-Z])(?=.*[@$!%*?&]).{8,}$/;
    const phonePattern = /^\d{10}$/;

    // Validation functions
    function isEmailValid(email) {
      return emailPattern.test(email);
    }

    function isPasswordValid(password) {
      return passwordPattern.test(password);
    }

    function isPhoneValid(phone) {
      return phonePattern.test(phone);
    }

    // Toggle error messages
    function toggleEmailError() {
      if (isEmailValid(emailInput.value)) {
        emailError.style.display = 'none';
      } else {
        emailError.style.display = 'block';
      }
    }

    function togglePasswordError() {
      if (isPasswordValid(passwordInput.value)) {
        passwordError.style.display = 'none';
      } else {
        passwordError.style.display = 'block';
      }
    }

    function togglePhoneError() {
      if (isPhoneValid(phoneInput.value)) {
        phoneError.style.display = 'none';
      } else {
        phoneError.style.display = 'block';
      }
    }

    // Event listeners
    emailInput.addEventListener('input', toggleEmailError);
    passwordInput.addEventListener('input', togglePasswordError);
    phoneInput.addEventListener('input', togglePhoneError);

    // Form submission validation
    signupForm.addEventListener('submit', function(event) {
      let valid = true;

      if (!isEmailValid(emailInput.value)) {
        valid = false;
        emailError.style.display = 'block';
        emailInput.focus();
      } else {
        emailError.style.display = 'none';
      }

      if (!isPasswordValid(passwordInput.value)) {
        valid = false;
        passwordError.style.display = 'block';
        passwordInput.focus();
      } else {
        passwordError.style.display = 'none';
      }

      if (!isPhoneValid(phoneInput.value)) {
        valid = false;
        phoneError.style.display = 'block';
        phoneInput.focus();
      } else {
        phoneError.style.display = 'none';
      }

      if (!valid) {
        event.preventDefault();
      }
    });