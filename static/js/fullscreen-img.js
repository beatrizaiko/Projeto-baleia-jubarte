document.addEventListener("DOMContentLoaded", function () {

  if (!document.getElementById("imagem-tela-cheia")) {
    var div = document.createElement("div");
    div.id = "imagem-tela-cheia";
    div.style.display = "none";
    div.style.position = "fixed";
    div.style.top = "0";
    div.style.left = "0";
    div.style.width = "100vw";
    div.style.height = "100vh";
    div.style.background = "rgba(0,0,0,0.93)";
    div.style.zIndex = "9999";
    div.style.justifyContent = "center";
    div.style.alignItems = "center";
    div.style.cursor = "zoom-out";
    div.style.transition = "opacity 0.2s";
    div.innerHTML =
      '<img id="imagem-grande" src="" style="max-width:90vw; max-height:90vh; box-shadow:0 4px 22px #000; border-radius:6px;">';

    document.body.appendChild(div);

    div.addEventListener("click", function () {
      div.style.display = "none";
      document.getElementById("imagem-grande").src = "";
    });
  }

  document.querySelectorAll("main.diagramas figure img").forEach(function (img) {
    img.style.cursor = "zoom-in";
    img.addEventListener("click", function () {
      var div = document.getElementById("imagem-tela-cheia");
      var grande = document.getElementById("imagem-grande");
      grande.src = img.src;
      div.style.display = "flex";
    });
  });
});
