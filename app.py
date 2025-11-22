from flask import Flask, render_template, jsonify, request, abort
import uml_generator
from scripts.evaluation_system import evaluate_proposal
import os, json, traceback
from datetime import datetime
from dotenv import load_dotenv
from PyPDF2 import PdfReader

def extrair_texto_pdf(caminho_arquivo):
    texto = ""
    try:
        if not os.path.exists(caminho_arquivo):
            texto += f"\n[Arquivo não encontrado: {caminho_arquivo}]\n"
            return texto
        reader = PdfReader(caminho_arquivo)
        for page in reader.pages:
            texto += (page.extract_text() or "") + "\n"
    except Exception as e:
        texto += f"\n[Erro ao processar PDF: {str(e)}]\n"
    return texto

def apenas_pdfs(lista_arquivos):
    return [c for c in lista_arquivos if c.lower().endswith(".pdf")]

load_dotenv()
try:
    from perplexity import Perplexity
    PERPLEXITY_API_KEY = os.getenv("PERPLEXITY_API_KEY")
    client = Perplexity(api_key=PERPLEXITY_API_KEY) if PERPLEXITY_API_KEY else None
except ImportError:
    client = None
    PERPLEXITY_API_KEY = None

app = Flask(__name__)

ALLOWED_PAGES = {
    "index", "header", "footer", "educacao", "equipe", "historia",
    "missao", "pesquisa", "politicas", "projetos-jubarte", "turismo",
    "uml", "ia", "apoie"
}

LIMITE_MENSAL = 5.0
CUSTO_ESTIMADO_POR_CHAMADA = 0.10
USAGE_FILE = "usage.json"

def carregar_uso():
    if not os.path.exists(USAGE_FILE):
        return {"mes": None, "consumo": 0.0}
    try:
        with open(USAGE_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {"mes": None, "consumo": 0.0}

def salvar_uso(uso):
    with open(USAGE_FILE, "w", encoding="utf-8") as f:
        json.dump(uso, f, ensure_ascii=False, indent=2)

def verificar_uso_disponivel():
    uso = carregar_uso()
    mes_atual = datetime.now().strftime("%Y-%m")
    if uso["mes"] != mes_atual:
        uso = {"mes": mes_atual, "consumo": 0.0}
        salvar_uso(uso)
    return uso

def atualizar_uso():
    uso = verificar_uso_disponivel()
    uso["consumo"] += CUSTO_ESTIMADO_POR_CHAMADA
    salvar_uso(uso)

def pode_usar_api():
    uso = verificar_uso_disponivel()
    return uso["consumo"] + CUSTO_ESTIMADO_POR_CHAMADA <= LIMITE_MENSAL

@app.route("/enviar_apoio", methods=["POST"])
def enviar_apoio():
    try:
        data = request.get_json(force=True)
        nome = (data.get("nome") or "").strip()
        email = (data.get("email") or "").strip()
        valor = data.get("valor")
        tipo = (data.get("tipo") or "").strip()
        mensagem = (data.get("mensagem") or "").strip()
        data_envio = data.get("data")
        erros = []
        if not nome or len(nome) < 3:
            erros.append("O nome deve ter pelo menos 3 caracteres.")
        if not email or "@" not in email or "." not in email:
            erros.append("Informe um e-mail válido.")
        if tipo not in ["doacao", "voluntariado", "parceria"]:
            erros.append("Tipo de apoio inválido.")
        if valor is None or valor < 0:
            erros.append("O valor deve ser um número positivo.")
        if erros:
            return jsonify({"erro": True, "mensagens": erros}), 400

        APOIOS_FILE = "apoios.json"
        apoios = []
        if os.path.exists(APOIOS_FILE):
            try:
                with open(APOIOS_FILE, "r", encoding="utf-8") as f:
                    apoios = json.load(f)
            except Exception:
                apoios = []
        novo_apoio = {
            "nome": nome,
            "email": email,
            "valor": valor,
            "tipo": tipo,
            "mensagem": mensagem,
            "data": data_envio
        }
        apoios.append(novo_apoio)
        with open(APOIOS_FILE, "w", encoding="utf-8") as f:
            json.dump(apoios, f, indent=2, ensure_ascii=False)
        print(f"[APOIO] {nome} ({email}) - Tipo: {tipo} - Valor: R${valor:.2f}")
        return jsonify({
            "erro": False,
            "mensagem": f"💙 Obrigado, {nome}! Seu apoio foi registrado com sucesso em {data_envio}."
        }), 200

    except Exception as e:
        print("Erro ao processar apoio:", e)
        return jsonify({
            "erro": True,
            "mensagens": ["❌ Ocorreu um erro ao registrar seu apoio. Tente novamente."]
        }), 500

@app.route("/")
def index():
    try:
        uml_generator.gerar_casos_uso()
        uml_generator.gerar_classes()
        uml_generator.gerar_atividades()
    except Exception as e:
        print("⚠ Erro ao gerar UMLs:", e)
    return render_template("index.html")

@app.route("/pagina/<nome>")
def pagina(nome):
    if nome not in ALLOWED_PAGES:
        abort(404)
    try:
        return render_template(f"{nome}.html")
    except Exception as e:
        print(f"Erro ao tentar abrir template {nome}.html: {e}")
        abort(404)

@app.route("/avaliar_local", methods=["POST"])
def avaliar_local():
    try:
        data = request.get_json(force=True)
        anexos = data.get("documentos", [])
        if isinstance(anexos, str):
            anexos = [anexos]
        pdfs = apenas_pdfs(anexos)
        if not pdfs or len(pdfs) != len(anexos):
            return jsonify({"erro": "Só são aceitos arquivos PDF como anexo!"}), 400
        resultado = evaluate_proposal(data)
        return jsonify(resultado), 200
    except Exception as e:
        print("❌ Erro na avaliação local:", e)
        traceback.print_exc()
        return jsonify({"erro": f"Erro no backend: {str(e)}"}), 500

@app.route("/avaliar_ia", methods=["POST"])
def avaliar_ia():
    if not client or not PERPLEXITY_API_KEY:
        return jsonify({"erro": "IA externa (Perplexity) não configurada."}), 400
    if not pode_usar_api():
        return jsonify({"erro": "Limite mensal da API Perplexity atingido."}), 429
    try:
        data = request.get_json(force=True)
        anexos = data.get("documentos", [])
        if isinstance(anexos, str):
            anexos = [anexos]
        pdfs = apenas_pdfs(anexos)
        if not pdfs or len(pdfs) != len(anexos):
            return jsonify({"erro": "Só são aceitos arquivos PDF como anexo!"}), 400
        texto_anexos = ""
        for arquivo in pdfs:
            texto_anexos += extrair_texto_pdf(arquivo)
        prompt = (
            "Você é um avaliador de projetos ambientais. \n"
            "Primeiro, apresente as notas nos critérios abaixo NUMERICAMENTE neste formato exato (sem legendas):\n"
            "- **Impacto Ambiental**: (de 0 até 30)\n"
            "- **Técnica**: (de 0 até 25)\n"
            "- **Financeira**: (de 0 até 20)\n"
            "- **Tecnologia (IA)**: (de 0 até 15)\n"
            "- **Comunidade**: (de 0 até 10)\n"
            "Logo após, escreva uma explicação sobre sua avaliação dos critérios e das notas atribuídas, recomendando melhorias.\n"
            f"Proposta:\n{json.dumps(data, indent=2, ensure_ascii=False)}\n"
            f"Conteúdo dos documentos anexos:\n{texto_anexos}"
        )
        response = client.chat.completions.create(
            model="sonar",
            messages=[{"role": "user", "content": prompt}],
            stream=False
        )
        texto = ""
        if getattr(response, 'choices', None) and hasattr(response.choices[0], 'message'):
            texto = response.choices[0].message.content.strip()
        else:
            return jsonify({"erro": "Resposta inesperada da IA externa."}), 500
        atualizar_uso()
        return jsonify({
            "resposta_ia": texto,
            "consumo_atual": verificar_uso_disponivel()
        }), 200
    except Exception as e:
        print("❌ Erro na API Perplexity:", e)
        traceback.print_exc()
        return jsonify({"erro": f"Falha ao consultar a IA externa: {str(e)}"}), 500

if __name__ == "__main__":
    print("🚀 Servidor Flask rodando em modo debug.")
    print("🔑 Perplexity API Key:", "Configurada" if PERPLEXITY_API_KEY else "Não configurada")
    app.run(debug=True)
