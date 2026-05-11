/* ============================================================
   SWACHH BHARAT WASTE TRACKER — main.js
   ============================================================ */

// Auto-dismiss flash messages after 4 seconds
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('.flash-alert').forEach(alert => {
    setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      if (bsAlert) bsAlert.close();
    }, 4000);
  });

  // Highlight active nav link
  const path = window.location.pathname;
  document.querySelectorAll('.navbar-nav .nav-link').forEach(link => {
    if (link.getAttribute('href') === path) link.classList.add('active');
  });

  // Mobile sidebar toggle
  const sidebarToggle = document.getElementById('sidebarToggle');
  const sidebar = document.getElementById('sidebar');
  if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener('click', () => sidebar.classList.toggle('show'));
  }

  // Fetch pending count for admin sidebar badge
  const badge = document.getElementById('pending-count');
  if (badge) {
    fetch('/admin/api/complaints/stats')
      .then(r => r.json())
      .then(data => {
        if (data.pending > 0) {
          badge.textContent = data.pending;
          badge.style.display = 'inline-block';
        }
      })
      .catch(() => {});
  }

  // Animate stat numbers
  document.querySelectorAll('.stat-card-value, .kpi-value').forEach(el => {
    const target = parseInt(el.textContent.replace(/[^0-9.]/g, ''), 10);
    if (!isNaN(target) && target > 0) {
      let current = 0;
      const step = Math.max(1, Math.ceil(target / 40));
      const timer = setInterval(() => {
        current = Math.min(current + step, target);
        el.textContent = el.textContent.includes('%') ? current + '%' : current;
        if (current >= target) clearInterval(timer);
      }, 25);
    }
  });
});

// Toggle password visibility
function togglePassword(inputId, btn) {
  const input = document.getElementById(inputId);
  const icon = btn.querySelector('i');
  if (input.type === 'password') {
    input.type = 'text';
    icon.classList.replace('fa-eye', 'fa-eye-slash');
  } else {
    input.type = 'password';
    icon.classList.replace('fa-eye-slash', 'fa-eye');
  }
}

// Confirm before form submit
function confirmAction(message) {
  return confirm(message || 'Are you sure?');
}
