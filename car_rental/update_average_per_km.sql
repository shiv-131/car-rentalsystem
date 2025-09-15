UPDATE cars
SET average_per_km = ROUND(5 + (RAND() * 15), 2);
