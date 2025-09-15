      // Client-side age validation for 21+
    document.getElementById('bookingForm').addEventListener('submit', function(e) {
      var dob = document.getElementById('dob').value;
      if (dob) {
        var dobDate = new Date(dob);
        var today = new Date();
        var age = today.getFullYear() - dobDate.getFullYear();
        var m = today.getMonth() - dobDate.getMonth();
        if (m < 0 || (m === 0 && today.getDate() < dobDate.getDate())) {
          age--;
        }
        if (age < 21) {
          alert('You must be at least 21 years old to book a car.');
          e.preventDefault();
          return false;
        }
      }
    });