        function updateClock() {
            const now = new Date();
            document.getElementById("clock").innerText = now.toLocaleTimeString();
        }
        setInterval(updateClock, 1000);
        updateClock();

        const subFilterSelect = document.getElementById("subFilterSelect");

        function updateSubFilter() {
            const filter = document.getElementById("filterSelect").value;
            subFilterSelect.innerHTML = '';

            let options = [];
            if (filter === 'brand') {
                options = ["All", "Toyota", "Honda", "Ford", "BMW", "Mahindra"];
            } else if (filter === 'price') {
                options = ["All", "0-5000", "5000-10000", "10000-20000", "20000+"];
            } else if (filter === 'model') {
                options = ["All", "Sedan", "SUV", "Hatchback", "Coupe"];
        
            } else {
                options = ["All"];
            }

            for (let opt of options) {
                let option = document.createElement("option");
                option.value = opt.toLowerCase().replace(/ /g, "-");
                option.text = opt;
                subFilterSelect.appendChild(option);
            }
        }

        function filterCars() {
            const searchValue = document.getElementById("searchInput").value.toLowerCase();
            const filter = document.getElementById("filterSelect").value;
            const subFilter = document.getElementById("subFilterSelect").value;
            const carList = document.getElementById("carList");
            const cards = carList.getElementsByClassName('car-card');

            for (let i = 0; i < cards.length; i++) {
                const nameElem = cards[i].querySelector('.car-name');
                const metaElem = cards[i].querySelector('.car-meta');
                const badgeElem = cards[i].querySelector('.badge');

                const carName = nameElem.textContent.toLowerCase();
                const carMeta = metaElem.textContent.toLowerCase();
                const availability = badgeElem.textContent.toLowerCase();

                const brand = carMeta.split('|')[0].replace('brand:', '').trim().toLowerCase();
                const model = carMeta.split('|')[1].replace('model:', '').trim().toLowerCase();
                const price = carMeta.split('|')[2].replace('₹', '').replace('/day', '').trim();

                let matchesSearch = carName.includes(searchValue) || carMeta.includes(searchValue);
                let matchesFilter = true;

                if (subFilter !== "all") {
                    if (filter === 'brand') {
                        matchesFilter = brand === subFilter;
                    } else if (filter === 'model') {
                        matchesFilter = model === subFilter;
                    } else if (filter === 'availability') {
                        matchesFilter = availability === subFilter.replace(/-/g, " ");
                    } else if (filter === 'price') {
                        const priceNum = parseFloat(price.replace(/,/g, ''));
                        if (subFilter === "0-5000") matchesFilter = priceNum >= 0 && priceNum <= 5000;
                        if (subFilter === "5000-10000") matchesFilter = priceNum > 5000 && priceNum <= 10000;
                        if (subFilter === "10000-20000") matchesFilter = priceNum > 10000 && priceNum <= 20000;
                        if (subFilter === "20000+") matchesFilter = priceNum > 20000;
                    }
                }

                if (matchesSearch && matchesFilter) {
                    cards[i].style.display = "";
                    nameElem.innerHTML = highlightText(nameElem.textContent, searchValue);
                    metaElem.innerHTML = highlightText(metaElem.textContent, searchValue);
                } else {
                    cards[i].style.display = "none";
                }
            }
        }

        function highlightText(text, search) {
            if (!search) return text;
            const regex = new RegExp(`(${search})`, 'gi');
            return text.replace(regex, '<span class="highlight">$1</span>');
        }