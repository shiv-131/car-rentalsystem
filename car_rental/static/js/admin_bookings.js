    // 🔍 Search Filter
    document.getElementById("searchInput").addEventListener("keyup", function() {
      let filter = this.value.toLowerCase();
      let rows = document.querySelectorAll("#bookingsTable tbody tr");
      rows.forEach(row => {
        let text = row.innerText.toLowerCase();
        row.style.display = text.includes(filter) ? "" : "none";
      });
    });

    // ✨ Row Click Highlight
    document.querySelectorAll("#bookingsTable tbody tr").forEach(row => {
      row.addEventListener("click", () => {
        document.querySelectorAll("#bookingsTable tbody tr").forEach(r => r.classList.remove("selected-row"));
        row.classList.add("selected-row");
      });
    });

    // ⏰ Clock
    function updateClock() {
      const now = new Date();
      document.getElementById("clock").innerText = now.toLocaleTimeString();
    }
    updateClock();
    setInterval(updateClock, 1000);
