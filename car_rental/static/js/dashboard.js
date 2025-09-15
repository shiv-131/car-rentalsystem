// Dynamic greeting
    function setGreeting() {
      const hours = new Date().getHours();
      let greet = "Welcome";
      if (hours < 12) greet = "Good Morning";
      else if (hours < 18) greet = "Good Afternoon";
      else greet = "Good Evening";

      // Use the userName variable passed from the backend
      document.getElementById("greeting").innerHTML = greet + ", " + userName + " 👋";
    }

    // Live clock at top-right
    function updateClock() {
      const now = new Date();
      document.getElementById("clock").innerText =
        now.toLocaleTimeString();
    }

    setGreeting();
    updateClock();
    setInterval(updateClock, 1000);