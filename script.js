// Weather Dashboard — script.js
// Placeholder for future interactivity.
// Currently the page is a static layout filled with sample data.

(() => {
  'use strict';

  const cityInput = document.getElementById('city-input');
  const searchForm = document.querySelector('.search-form');

  // Example: future hook to handle search submissions
  searchForm.addEventListener('submit', (event) => {
    event.preventDefault();
    const city = cityInput.value.trim();
    if (!city) return;

    // TODO: Fetch real weather data and update the cards below:
    // document.getElementById('current-city').textContent = city;
    // document.getElementById('current-temp').textContent = '…';
    // document.getElementById('current-icon').textContent = '…';
    // document.getElementById('current-conditions').textContent = '…';
    // document.getElementById('current-wind').textContent = '…';
    // document.getElementById('current-humidity').textContent = '…';
    // Update each forecast card via forecast-high-0 … forecast-low-6 etc.

    console.log('Search for:', city);
  });
})();
