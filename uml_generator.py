from graphviz import Digraph
import os

OUT_DIR = os.path.join("static", "uml")
os.makedirs(OUT_DIR, exist_ok=True)

def gerar_casos_uso():
    g = Digraph('UseCase', format='png')
    g.attr(rankdir='LR', size='14,8')

    g.node('Usuario', 'Usuário', shape='ellipse')
    # Proposta IA
    g.node('IniciarProposta', 'Iniciar proposta IA', shape='oval')
    g.node('PreencherIA', 'Preencher dados da proposta', shape='oval')
    g.node('AnexarDocs', 'Anexar documentos', shape='oval')
    g.node('EscolherModoIA', 'Selecionar IA Local/Perplexity', shape='oval')
    g.node('EnviarIA', 'Enviar proposta', shape='oval')
    g.node('ReceberAnalise', 'Receber relatório da IA', shape='oval')
    # Apoiar Projeto
    g.node('IniciarApoio', 'Iniciar apoio', shape='oval')
    g.node('PreencherApoio', 'Preencher dados pessoais e valor', shape='oval')
    g.node('EscolherTipo', 'Selecionar tipo (doação/voluntário/parceria)', shape='oval')
    g.node('EnviarApoio', 'Confirmar e enviar apoio', shape='oval')
    g.node('ReceberMsg', 'Receber mensagem de agradecimento', shape='oval')

    # Relacionamentos IA
    g.edge('Usuario', 'IniciarProposta')
    g.edge('IniciarProposta', 'PreencherIA', label='«include»')
    g.edge('PreencherIA', 'AnexarDocs', label='«include»')
    g.edge('AnexarDocs', 'EscolherModoIA', label='«include»')
    g.edge('EscolherModoIA', 'EnviarIA', label='«include»')
    g.edge('EnviarIA', 'ReceberAnalise', label='«include»')

    # Relacionamentos Apoio
    g.edge('Usuario', 'IniciarApoio')
    g.edge('IniciarApoio', 'PreencherApoio', label='«include»')
    g.edge('PreencherApoio', 'EscolherTipo', label='«include»')
    g.edge('EscolherTipo', 'EnviarApoio', label='«include»')
    g.edge('EnviarApoio', 'ReceberMsg', label='«include»')

    out_file = os.path.join(OUT_DIR, 'usecase')
    g.render(filename=out_file, cleanup=True)
    print(f"usecase.png gerado!")

if __name__ == "__main__":
    gerar_casos_uso()

def gerar_atividades():
    g = Digraph('Activity', format='png')
    g.attr(rankdir='LR', size='17,10')

    # --- Atividade Apoiar Projeto ---
    g.node('InicioA', 'Início Apoiar', shape='circle')
    g.node('PreencherA', 'Preencher dados\n(nome, email, valor, tipo, mensagem)')
    g.node('ValidaA', 'Validar formulário')
    g.node('SalvarA', 'Gravar em apoios.json')
    g.node('MsgA', 'Exibir mensagem de agradecimento')
    g.node('FimA', 'Fim', shape='doublecircle')

    g.edge('InicioA', 'PreencherA')
    g.edge('PreencherA', 'ValidaA')
    g.edge('ValidaA', 'SalvarA', label='Válido')
    g.edge('ValidaA', 'PreencherA', label='Inválido', style='dashed')
    g.edge('SalvarA', 'MsgA')
    g.edge('MsgA', 'FimA')

    g.node('Separator', '-----------------', shape='plaintext')

    # --- Atividade Proposta IA ---
    g.node('InicioIA', 'Início Proposta IA', shape='circle')
    g.node('PreencherIA', 'Preencher dados\n(titulo, resumo, valor, etc)')
    g.node('Anexar', 'Anexar documentos')
    g.node('ModoIA', 'Selecionar IA Local/Perplexity')
    g.node('ValidarIA', 'Validar formulário')
    g.node('EnviarIA', 'Enviar para avaliação')
    g.node('ProcessaIA', 'Processar análise (IA Local ou Perplexity)')
    g.node('MostraRel', 'Exibir relatório de análise')
    g.node('FimIA', 'Fim', shape='doublecircle')

    g.edge('InicioIA', 'PreencherIA')
    g.edge('PreencherIA', 'Anexar')
    g.edge('Anexar', 'ModoIA')
    g.edge('ModoIA', 'ValidarIA')
    g.edge('ValidarIA', 'EnviarIA', label='Válido')
    g.edge('ValidarIA', 'PreencherIA', label='Inválido', style='dashed')
    g.edge('EnviarIA', 'ProcessaIA')
    g.edge('ProcessaIA', 'MostraRel')
    g.edge('MostraRel', 'FimIA')

    out_file = os.path.join(OUT_DIR, 'atividade')
    g.render(filename=out_file, cleanup=True)
    print(f"atividade.png gerado!")

if __name__ == "__main__":
    gerar_atividades()

def gerar_sequencia():
    g = Digraph('Sequence', format='png')
    g.attr(rankdir='LR', size='22,7')
    g.attr('node', shape='rect')

    g.node('UsuarioA', 'Usuário (Apoio)')
    g.node('FormA', 'Formulário Apoio')
    g.node('APIA', 'API Flask')
    g.node('JSONA', 'apoios.json (arquivo)')

    g.edge('UsuarioA', 'FormA', 'Preenche dados')
    g.edge('FormA', 'APIA', 'POST /enviar_apoio')
    g.edge('APIA', 'JSONA', 'Grava apoio')
    g.edge('APIA', 'FormA', 'Mensagem de agradecimento')
    g.edge('FormA', 'UsuarioA', 'Exibe agradecimento')

    g.node('UsuarioIA', 'Usuário (IA)')
    g.node('FormIA', 'Formulário Proposta IA')
    g.node('APIIA', 'API Flask')
    g.node('IALocal', 'Módulo IA Local')
    g.node('IAPerp', 'API Perplexity (externa)')

    g.edge('UsuarioIA', 'FormIA', 'Preenche e submete dados/arquivos')
    g.edge('FormIA', 'APIIA', 'POST /avaliar_local ou /avaliar_ia')
    g.edge('APIIA', 'IALocal', 'Processa local (se local)')
    g.edge('APIIA', 'IAPerp', 'Consulta IA Perplexity (se Perplexity)')
    g.edge('IALocal', 'APIIA', 'Relatório IA')
    g.edge('IAPerp', 'APIIA', 'Relatório IA')
    g.edge('APIIA', 'FormIA', 'Retorna relatório')
    g.edge('FormIA', 'UsuarioIA', 'Exibe relatório')

    out_file = os.path.join(OUT_DIR, 'sequencia')
    g.render(filename=out_file, cleanup=True)
    print(f"sequencia.png gerado!")

if __name__ == "__main__":
    gerar_sequencia()

def gerar_componentes():
    g = Digraph('Component', format='png')
    g.attr(rankdir='LR', size='18,6')
    g.node('FrontEnd', 'Web Frontend (HTML/JS)', shape='component')
    g.node('API', 'API Flask', shape='component')
    g.node('IA_Local', 'evaluation_system.py (IA Local)', shape='component')
    g.node('Perplexity', 'API Perplexity (externa)', shape='component')
    g.node('APOIOS', 'apoios.json (arquivo)', shape='component')
    g.node('USAGE', 'usage.json (arquivo)', shape='component')

    g.edge('FrontEnd', 'API', label='HTTP POST/GET')
    g.edge('API', 'APOIOS', label='Grava/Lê apoios')
    g.edge('API', 'USAGE', label='Grava/Lê consumo Perplexity')
    g.edge('API', 'IA_Local', label='Avaliação local')
    g.edge('API', 'Perplexity', label='Avaliação IA externa')

    out_file = os.path.join(OUT_DIR, 'componentes')
    g.render(filename=out_file, cleanup=True)
    print(f"componentes.png gerado!")

if __name__ == "__main__":
    gerar_componentes()

def gerar_classes():
    g = Digraph('Classes', format='png')
    g.attr(rankdir='LR', size='19,9')

    # Usuário
    g.node('Usuario', '''{Usuario|
+ preencherFormulario(tipo: str)\l
}''', shape='record')

    # Proposta IA
    g.node('PropostaIA', '''{PropostaIA|
+ titulo: str\l
+ resumo: str\l
+ valorsolicitado: float\l
+ duracaoanos: int\l
+ metodologia: str\l
+ indicadoresambientais: str\l
+ documentos: list\l
+ usoia: bool\l
+ participacaocomunitaria: bool\l
|
+ preencherCampos(): None\l
+ anexarDocumentos(): None\l
+ definirModoIA(): None\l
+ enviar(): bool\l
}''', shape='record')

    # Análise IA
    g.node('AnaliseIA', '''{AnaliseIA|
+ relatorio: str\l
|
+ receberRelatorio(): str\l
}''', shape='record')

    # Apoio ao Projeto
    g.node('ApoioProjeto', '''{ApoioProjeto|
+ nome: str\l
+ email: str\l
+ valor: float\l
+ tipo: str\l
+ mensagem: str\l
|
+ enviarApoio(): bool\l
}''', shape='record')

    g.edge('Usuario', 'PropostaIA', label='preenche')
    g.edge('PropostaIA', 'AnaliseIA', label='gera relatório')
    g.edge('Usuario', 'ApoioProjeto', label='envia')

    out_file = os.path.join(OUT_DIR, 'classe')
    g.render(filename=out_file, cleanup=True)
    print(f"classe.png gerado!")

if __name__ == "__main__":
    gerar_classes()
