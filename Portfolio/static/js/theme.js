document.addEventListener('DOMContentLoaded', () => {
  const toggleBtn = document.getElementById('themeToggle');
  const body = document.getElementById('body');

  // ✅ Apply saved theme if exists
  const savedTheme = localStorage.getItem('theme') || 'light';
  body.classList.add(savedTheme);

  // ✅ Set correct icon
  toggleBtn.classList.remove('fa-moon', 'fa-sun');
  toggleBtn.classList.add(savedTheme === 'dark' ? 'fa-sun' : 'fa-moon');

  // ✅ Toggle logic
  toggleBtn.addEventListener('click', () => {
    const isDark = body.classList.contains('dark');

    body.classList.remove(isDark ? 'dark' : 'light');
    body.classList.add(isDark ? 'light' : 'dark');

    localStorage.setItem('theme', isDark ? 'light' : 'dark');

    toggleBtn.classList.toggle('fa-moon');
    toggleBtn.classList.toggle('fa-sun');
  });
});
