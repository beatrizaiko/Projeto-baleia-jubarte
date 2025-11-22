function coletarDados() {
  const inputDocs = document.getElementById("documentos");
  let docs = [];
  if (inputDocs && inputDocs.files && inputDocs.files.length > 0) {
    docs = Array.from(inputDocs.files)
      .filter(file => file.name.toLowerCase().endsWith(".pdf"))
      .map(file => file.name);
  }

  return {
    titulo: document.getElementById("titulo")?.value.trim() || "",
    resumo: document.getElementById("resumo")?.value.trim() || "",
    valor_solicitado: parseFloat(document.getElementById("valor")?.value) || 0,
    duracao_anos: parseInt(document.getElementById("duracao")?.value) || 1,
    metodologia: document.getElementById("metodologia")?.value.trim() || "",
    indicadores_ambientais: document.getElementById("indicadores")?.value.trim() || "",
    documentos: docs,
    uso_ia: document.getElementById("usaIA")?.checked,
    participacao_comunitaria: document.getElementById("comunidade")?.checked,
  };
}

function validarCampos() {
  document.querySelectorAll(".campo-invalido").forEach(el => el.classList.remove("campo-invalido"));
  document.querySelectorAll("label span.obrigatorio").forEach(el => el.remove());

  let valido = true;
  const campos = ["titulo", "resumo", "valor", "duracao", "metodologia", "indicadores"];

  campos.forEach(id => {
    const campo = document.getElementById(id);
    const label = document.querySelector(`label[for="${id}"]`);
    const valor = campo?.value.trim();
    if (!valor) {
      valido = false;
      campo.classList.add("campo-invalido");
      if (!label.querySelector(".obrigatorio")) {
        const span = document.createElement("span");
        span.textContent = " *";
        span.classList.add("obrigatorio");
        label.appendChild(span);
      }
    }
  });

  // Validação do campo de documentos (PDF obrigatório)
  const inputDocs = document.getElementById("documentos");
  if (inputDocs && inputDocs.files && inputDocs.files.length > 0) {
    for (let file of inputDocs.files) {
      if (!file.name.toLowerCase().endsWith(".pdf")) {
        inputDocs.classList.add("campo-invalido");
        valido = false;
        mostrarErroDocumento("Só arquivos PDF são permitidos!");
        break;
      } else {
        mostrarErroDocumento("");
      }
    }
  } else {
    // opcional: valide se quer documentos obrigatórios
    // mostrarErroDocumento("Selecione ao menos 1 PDF.");
    // valido = false;
    // (remova se não quiser que seja obrigatório)
  }

  const valor = parseFloat(document.getElementById("valor")?.value);
  const duracao = parseInt(document.getElementById("duracao")?.value);
  if (isNaN(valor) || valor <= 0) {
    document.getElementById("valor").classList.add("campo-invalido");
    valido = false;
  }
  if (isNaN(duracao) || duracao <= 0) {
    document.getElementById("duracao").classList.add("campo-invalido");
    valido = false;
  }

  return valido;
}

function mostrarErroDocumento(msg) {
  let erroDiv = document.getElementById("erro-documento");
  if (!erroDiv) {
    erroDiv = document.createElement("div");
    erroDiv.id = "erro-documento";
    erroDiv.style.color = "#b00";
    erroDiv.style.marginBottom = "10px";
    const form = document.getElementById("formProposta");
    form.parentElement.insertBefore(erroDiv, form);
  }
  erroDiv.textContent = msg || "";
}

document.getElementById("documentos").addEventListener('change', function (ev) {
  const files = ev.target.files;
  for (let i = 0; i < files.length; i++) {
    if (!files[i].name.toLowerCase().endsWith('.pdf')) {
      mostrarErroDocumento("Somente arquivos PDF são permitidos!");
      ev.target.value = ""; // limpa seleção
      return;
    }
  }
  mostrarErroDocumento("");
});

function extrairNotasDeMotivos(motivos) {
  return (motivos || []).map(motivo => {
    const m = motivo.match(/: *([\d\.]+) *\//);
    return m ? parseFloat(m[1]) : 0;
  });
}
function extrairNotas(texto) {
  const arr = [];
  const regex = /- \*\*(.*?)\*\*: (\d+)/g;
  let m;
  while ((m = regex.exec(texto))) arr.push(parseInt(m[2]));
  return arr.length === 5 ? arr : [0, 0, 0, 0, 0];
}
function formatarRespostaLocal(data) {
  let html = "<ul>";
  (data.motivos || []).forEach(motivo => {
    html += `<li>${motivo}</li>`;
  });
  html += "</ul>";
  if (data.recomendacao) html += `<div style="margin-top:12px;font-weight:bold;">Recomendação:</div> <div>${data.recomendacao}</div>`;
  return html;
}
function formatarRespostaIA(texto) {
  return texto
    .replace(/- \*\*(.*?)\*\*: (\d+)/g, (match, criterio, nota) => {
      let cor = "gray";
      let emoji = "⚪";
      const n = parseInt(nota);
      if (n >= 85) { cor = "green"; emoji = "🟢"; }
      else if (n >= 70) { cor = "orange"; emoji = "🟡"; }
      else { cor = "red"; emoji = "🔴"; }
      return `<li><span style="color:${cor};font-weight:bold">${criterio}:</span> ${nota} ${emoji}</li>`;
    })
    .replace(/\n/g, "<br>");
}
function desenharGraficoAval(notas) {
  if (!window.Chart) return;
  const el = document.getElementById("graficoNotas");
  if (!el) return;
  el.style.display = "block";
  if (el.chart) el.chart.destroy();
  el.chart = new Chart(el.getContext("2d"), {
    type: notas.length === 5 ? "radar" : "bar",
    data: {
      labels:
        notas.length === 5
          ? ["Impacto Ambiental", "Técnica", "Financeira", "Tecnologia (IA)", "Comunidade"]
          : ["Pontuação Total"],
      datasets: [
        {
          label: "Notas",
          data: notas,
          backgroundColor: "rgba(0, 123, 255, 0.2)",
          borderColor: "rgba(0, 123, 255, 1)",
          borderWidth: 2,
        },
      ],
    },
    options: {
      scale: { ticks: { beginAtZero: true, max: 100 } },
      plugins: { legend: { position: "bottom" } },
    },
  });
}

async function avaliarLocal() {
  if (!validarCampos()) return;
  const proposta = coletarDados();
  try {
    const response = await fetch("/avaliar_local", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(proposta),
    });
    const text = await response.text();
    try {
      const data = JSON.parse(text);
      if (data.erro) {
        document.getElementById("resultado").innerText = "Erro: " + (data.erro || "Erro ao avaliar local.");
        return;
      }
      document.getElementById("resultado").innerHTML = formatarRespostaLocal(data);
      desenharGraficoAval(extrairNotasDeMotivos(data.motivos));
    } catch {
      document.getElementById("resultado").innerText = "Erro JSON:\n" + text;
    }
  } catch (error) {
    document.getElementById("resultado").innerText = `Erro:\n${error.message}`;
  }
}

async function avaliarGPT() {
  if (!validarCampos()) return;

  document.getElementById("resultado").innerHTML = `
    <span id="ia-loading"><i class="fa fa-spinner fa-spin"></i> Analisando com IA... Aguarde!</span>
  `;

  const proposta = coletarDados();
  try {
    const response = await fetch("/avaliar_ia", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(proposta),
    });
    const text = await response.text();
    let data;
    try {
      data = JSON.parse(text);
    } catch {
      document.getElementById("resultado").innerText = "Erro JSON:\n" + text;
      return;
    }
    if (data.erro) {
      document.getElementById("resultado").innerText = "Erro IA: " + data.erro;
      return;
    }
    if (!data.resposta_ia || data.resposta_ia.trim() === "") {
      document.getElementById("resultado").innerText = "Nenhuma resposta recebida da IA.";
      return;
    }
    document.getElementById("resultado").innerHTML = formatarRespostaIA(data.resposta_ia);
    desenharGraficoAval(extrairNotas(data.resposta_ia));
  } catch (error) {
    document.getElementById("resultado").innerText = `Erro:\n${error.message}`;
  }
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("resultado").innerText = "Aguardando análise...";
});
