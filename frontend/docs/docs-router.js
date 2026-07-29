/**
 * AgentsRepos Docs Router
 * Handles hash-based navigation between doc sections.
 */

(function() {
  const content = document.getElementById('doc-content');
  const sidebar = document.getElementById('sidebar');

  function render(hash) {
    // Default to introduction
    const key = (hash || '#introduction').replace('#', '');
    const html = window.DOC_SECTIONS[key] || window.DOC_SECTIONS['introduction'];
    content.innerHTML = html;
    content.scrollTop = 0;

    // Update active sidebar link
    sidebar.querySelectorAll('a').forEach(a => {
      a.classList.remove('active');
      if (a.getAttribute('href') === '#' + key) {
        a.classList.add('active');
      }
    });

    // Update page title
    const title = html.match(/<h1[^>]*>(.*?)<\/h1>/);
    if (title) {
      const cleanTitle = title[1].replace(/<[^>]+>/g, '').trim();
      document.title = `${cleanTitle} — AgentsRepos Docs`;
    }
  }

  // Initial render
  render(window.location.hash || '#introduction');

  // Hash change
  window.addEventListener('hashchange', () => render(window.location.hash));
})();
