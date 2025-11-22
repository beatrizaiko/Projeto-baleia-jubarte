document.addEventListener('DOMContentLoaded', () => {
  const hero = document.querySelector('.hero');
  const images = [
    '/static/images/hero-1.jpg',
    '/static/images/hero-2.jpg',
    '/static/images/hero-3.jpg'
  ];

  let current = 0;
  const intervalTime = 5000;
  let intervalId;

  function setBackground() {
    hero.style.backgroundImage = `url('${images[current]}')`;
  }

  function nextImage() {
    current = (current + 1) % images.length;
    setBackground();
  }

  function prevImage() {
    current = (current - 1 + images.length) % images.length;
    setBackground();
  }

  function startAutoSlide() {
    intervalId = setInterval(nextImage, intervalTime);
  }

  function resetAutoSlide() {
    clearInterval(intervalId);
    startAutoSlide();
  }

  setBackground();
  startAutoSlide();

  const btnNext = document.querySelector('#next-btn');
  const btnPrev = document.querySelector('#prev-btn');

  btnNext.addEventListener('click', () => {
    nextImage();
    resetAutoSlide();
  });

  btnPrev.addEventListener('click', () => {
    prevImage();
    resetAutoSlide();
  });
});
