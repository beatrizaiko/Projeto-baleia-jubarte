fetch('/pagina/header')
  .then(response => response.text())
  .then(data => {
    document.getElementById('header-container').innerHTML = data;
  })
  .catch(err => console.error("Erro ao carregar header:", err));
