document.addEventListener('DOMContentLoaded', () => {
  const container = document.querySelector('main'); 
  if (!container) return;

  const modal = document.createElement('div');
  modal.classList.add('img-modal');

  const modalImg = document.createElement('img');
  modal.appendChild(modalImg);

  container.appendChild(modal);

  container.querySelectorAll('img.zoomable').forEach(img => {
    img.style.cursor = 'zoom-in';
    img.addEventListener('click', () => {
      modalImg.src = img.src;
      modal.classList.add('active');
    });
  });

  modal.addEventListener('click', (e) => {
    if (e.target === modal || e.target === modalImg) {
      modal.classList.remove('active');
      modalImg.src = '';
    }
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === "Escape" && modal.classList.contains('active')) {
      modal.classList.remove('active');
      modalImg.src = '';
    }
  });
});
