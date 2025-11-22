function formatarMoeda(input) {
  let valor = input.value.replace(/\D/g, ""); // remove tudo que não é número
  valor = (valor / 100).toFixed(2) + "";      // converte para decimal
  valor = valor.replace(".", ",");            // troca ponto por vírgula
  valor = valor.replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  input.value = "R$ " + valor;
}

function limparMoeda(valorFormatado) {
  if (!valorFormatado) return 0;
  return parseFloat(
    valorFormatado.replace(/[R$\s.]/g, "").replace(",", ".")
  ) || 0;
}

// Envia o apoio ao backend Flask
async function enviarApoio() {
  const nome = document.getElementById("nome").value.trim();
  const email = document.getElementById("email").value.trim();
  const valorCampo = document.getElementById("valor").value.trim();
  const tipo = document.getElementById("tipo").value;
  const mensagem = document.getElementById("mensagem").value.trim();
  const msg = document.getElementById("msg");

  const valor = limparMoeda(valorCampo);
  const erros = [];

  if (!nome || nome.length < 3) erros.push("Digite um nome válido.");
  if (!email.includes("@") || !email.includes(".")) erros.push("Digite um e-mail válido.");
  if (valor < 10) erros.push("O valor mínimo de apoio é R$ 10,00.");
  if (!tipo) erros.push("Selecione um tipo de apoio.");

  if (erros.length > 0) {
    msg.style.display = "block";
    msg.style.background = "#ffe0e0";
    msg.style.color = "#7a0000";
    msg.innerHTML = erros.join("<br>");
    return;
  }

  const apoio = {
    nome,
    email,
    valor,
    tipo,
    mensagem,
    data: new Date().toLocaleString("pt-BR")
  };

  try {
    const res = await fetch("/enviar_apoio", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(apoio)
    });

    const data = await res.json();
    msg.style.display = "block";

    if (data.erro) {
      msg.style.background = "#ffe0e0";
      msg.style.color = "#7a0000";
      msg.innerHTML = data.mensagens.join("<br>");
    } else {
      msg.style.background = "#e0ffe0";
      msg.style.color = "#033d1b";
      msg.innerText = data.mensagem;
      document.getElementById("formApoio").reset();
    }
  } catch (error) {
    console.error("Erro ao enviar apoio:", error);
    msg.style.display = "block";
    msg.style.background = "#ffe0e0";
    msg.style.color = "#7a0000";
    msg.innerText = "Ocorreu um erro inesperado. Tente novamente.";
  }
}
