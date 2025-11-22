fetch('/pagina/footer')
  .then(response => response.text())
  .then(data => {
    document.getElementById('footer-container').innerHTML = data;
  })
  .catch(err => console.error("Erro ao carregar footer:", err));
