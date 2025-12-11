// static/js/main.js

document.addEventListener('DOMContentLoaded', function() {
    console.log("main.js loaded");

    const productListContainer = document.getElementById('product-list-container');
    const searchInput = document.getElementById('product-search-input');
    const paginationContainer = document.getElementById('product-pagination');

    if (productListContainer && searchInput && paginationContainer) {
        let currentSearchQuery = searchInput.value;
        let currentPage = 1;

        function fetchProducts(page, searchQuery) {
            const url = `/products/?page=${page}&search=${searchQuery}`;
            fetch(url, {
                headers: {
                    'X-Requested-With': 'XMLHttpRequest' // Identify as AJAX request
                }
            })
            .then(response => response.text()) // Get HTML response
            .then(html => {
                const parser = new DOMParser();
                const doc = parser.parseFromString(html, 'text/html');
                
                // Extract new table body and pagination
                const newTableBody = doc.getElementById('product-table-body');
                const newPagination = doc.getElementById('product-pagination');

                if (newTableBody && newPagination) {
                    const oldTableBody = document.getElementById('product-table-body');
                    const oldPagination = document.getElementById('product-pagination');

                    if (oldTableBody) oldTableBody.innerHTML = newTableBody.innerHTML;
                    if (oldPagination) oldPagination.innerHTML = newPagination.innerHTML;
                    
                    // Update current state
                    currentPage = page;
                    currentSearchQuery = searchQuery;
                }
            })
            .catch(error => console.error('Error fetching products:', error));
        }

        // Search input event listener
        let searchTimeout;
        searchInput.addEventListener('keyup', function() {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(() => {
                fetchProducts(1, searchInput.value);
            }, 300); // Debounce search input
        });

        // Pagination links event listener (delegated)
        paginationContainer.addEventListener('click', function(event) {
            const link = event.target.closest('.page-link');
            if (link && !link.parentNode.classList.contains('disabled') && !link.parentNode.classList.contains('active')) {
                event.preventDefault();
                const url = new URL(link.href);
                const page = url.searchParams.get('page');
                fetchProducts(parseInt(page), currentSearchQuery);
            }
        });
    }
});
