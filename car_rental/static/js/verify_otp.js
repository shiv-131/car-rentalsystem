        document.addEventListener("DOMContentLoaded", function () {
            const otpInput = document.getElementById("otp");

            // Allow only numbers
            otpInput.addEventListener("input", function () {
                this.value = this.value.replace(/\D/g, ""); 
            });

            // 3 minutes timer
            let time = 180; // seconds
            const timerDisplay = document.getElementById("timer");

            const countdown = setInterval(() => {
                let minutes = Math.floor(time / 60);
                let seconds = time % 60;

                timerDisplay.textContent = `Time remaining: ${String(minutes).padStart(2, "0")}:${String(seconds).padStart(2, "0")}`;

                if (time <= 0) {
                    clearInterval(countdown);
                    window.location.href = "/register"; // redirect to register page
                }

                time--;
            }, 1000);
        });