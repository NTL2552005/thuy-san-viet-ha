document.querySelectorAll('[data-catalog-search]').forEach((searchInput) => {
  const grid = document.getElementById(searchInput.dataset.searchGrid);
  const resultCount = document.getElementById(searchInput.dataset.searchResults);
  const emptyMessage = document.getElementById(searchInput.dataset.searchEmpty);

  if (!grid || !resultCount || !emptyMessage) {
    throw new Error('Catalog search is missing its results, grid, or empty state.');
  }

  const cards = Array.from(grid.querySelectorAll('[data-search]'));
  const itemLabel = searchInput.dataset.searchLabel;

  function normalizeSearch(value) {
    return value
      .toLocaleLowerCase('vi')
      .normalize('NFD')
      .replace(/[\u0300-\u036f]/g, '')
      .replace(/đ/g, 'd')
      .trim();
  }

  function filterCards() {
    const query = normalizeSearch(searchInput.value);
    let visibleCount = 0;

    cards.forEach((card) => {
      const matches = normalizeSearch(card.dataset.search).includes(query);
      card.hidden = !matches;
      if (matches) visibleCount += 1;
    });

    resultCount.textContent = query
      ? `Tìm thấy ${visibleCount} / ${cards.length} ${itemLabel}.`
      : `Đang hiển thị ${cards.length} ${itemLabel}.`;
    emptyMessage.hidden = visibleCount > 0;
  }

  searchInput.addEventListener('input', filterCards);
});
